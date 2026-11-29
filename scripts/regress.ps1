#requires -Version 5.1
[CmdletBinding()]
param(
    [switch]$SkipAdapter
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath "$PSScriptRoot/..").Path
$mainRepo = 'E:/PROJECTS/ong_nghe_dien_tu'
$runs = (Resolve-Path -LiteralPath $mainRepo).Path + '\runs'
$started = [DateTime]::UtcNow
New-Item -ItemType Directory -Path $runs -Force | Out-Null
$run = (New-Item -ItemType Directory -Path "$runs/$($started.ToString('yyyyMMddTHHmmssZ'))_REGRESS").FullName
$idfRoot = 'E:/Espressif/esp-idf-v6.1.1'
$kicad = "$env:LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"
$freecadPython = "$env:LOCALAPPDATA/Programs/FreeCAD 1.1/bin/python.exe"
$fw = "$($repo.Replace('\', '/'))/firmware/capture_i2s"
$steps = [System.Collections.Generic.List[object]]::new()

function Get-Evidence([string]$Path) {
    [ordered]@{ path = (Get-Item -LiteralPath $Path).FullName
                sha256 = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
}

function Stop-Blocked([string]$Reason, [string]$Detail) {
    $errorInfo = [InvalidOperationException]::new($Detail)
    $errorInfo.Data['regression_reason'] = $Reason
    throw $errorInfo
}

function Find-Tool([string]$Name) {
    $tool = Get-Command -Name $Name -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if (-not $tool) { Stop-Blocked 'BLOCKED_TOOLCHAIN' "Thiếu công cụ: $Name" }
    $tool.Source
}

function Require-Input([string[]]$Paths) {
    foreach ($path in $Paths) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            Stop-Blocked 'BLOCKED_INPUT' "Thiếu đầu vào: $path"
        }
    }
}

function Invoke-Logged([string]$Program, [string]$Log, [string[]]$Argv = @()) {
    # PowerShell 5 có thể đưa stderr thông tin vào luồng lỗi.
    $ErrorActionPreference = 'Continue'
    $logPath = Join-Path $stageDir $Log
    $command = [ordered]@{ argv = @($Program) + $Argv; log = $logPath; exit_code = $null }
    $step.commands.Add($command)
    & $Program @Argv 2>&1 | ForEach-Object { $_.ToString() } |
        Out-File -LiteralPath $logPath -Encoding utf8 -ErrorAction Stop
    $command.exit_code = $LASTEXITCODE
    return $command.exit_code
}

function Invoke-Checked([string]$Program, [string]$Log, [string[]]$Argv = @()) {
    $code = Invoke-Logged $Program $Log $Argv
    if ($code -ne 0) { throw "$Program exit $code. Xem $Log." }
}

function Test-Imports([string]$Program, [string[]]$Prefix, [string]$Imports, [string]$Log = 'imports.log') {
    $code = Invoke-Logged $Program $Log ($Prefix + @('-c', "import $Imports"))
    if ($code -ne 0) {
        Stop-Blocked 'BLOCKED_TOOLCHAIN' "Không nạp được $Imports. Xem $Log."
    }
}

function Read-ChildManifest([string]$Path, [string]$TestId) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Thiếu manifest con: $Path" }
    $step.child_manifest = Get-Evidence $Path
    $child = Get-Content -LiteralPath $Path -Encoding UTF8 -Raw | ConvertFrom-Json
    $childHead = @($child.baseline_commit, $child.source.git_head, $child.baseline) |
        Where-Object { $_ } | Select-Object -First 1
    if ($child.test_id -ne $TestId -or $child.run_id -ne (Split-Path -Leaf (Split-Path -Parent $Path))) {
        throw "Manifest con sai test_id hoặc run_id: $Path"
    }
    if ($childHead -ne $baseline) { throw "Manifest con sai commit nguồn: $Path" }
    $step.child_outcome = $child.outcome
}

function Invoke-Verifier([string]$Script, [string]$TestId, [string[]]$Argv = @()) {
    Require-Input @($Script)
    $py = Find-Tool 'py.exe'
    $step.inputs = @(Get-Evidence $Script)
    $code = Invoke-Logged $py 'verify.log' (@('-3.10', $Script) + $Argv)
    # Entry point hiện hữu in thư mục run mới vào stdout.
    $childDirectories = @(Get-Content -LiteralPath "$stageDir/verify.log" -Encoding UTF8 |
        Where-Object { $_ -match '^[A-Za-z]:[/\\]' } |
        ForEach-Object { $_.Replace('/', '\') } |
        Where-Object { (Split-Path -Parent $_) -eq $runs -and
            (Split-Path -Leaf $_) -match "^\d{8}T\d{6}Z_$([regex]::Escape($TestId))_" })
    if ($childDirectories.Count -eq 1 -and
        (Test-Path -LiteralPath "$($childDirectories[0])/manifest.json" -PathType Leaf)) {
        Read-ChildManifest "$($childDirectories[0])/manifest.json" $TestId
    }
    if ($code -ne 0) { throw "$Script exit $code. Xem verify.log." }
    switch ($step.child_outcome) {
        'PASS' { $step.detail = 'Manifest con PASS.' }
        'BLOCKED' { Stop-Blocked 'BLOCKED_INPUT' 'Manifest con BLOCKED.' }
        'CONDITIONAL' { Stop-Blocked 'CONDITIONAL' 'Manifest con CONDITIONAL.' }
        default { throw "Thiếu manifest con hợp lệ hoặc outcome khác PASS. Xem verify.log." }
    }
}

function Invoke-Step([string]$Id, [string]$Evidence, [scriptblock]$Action) {
    $stageDir = (New-Item -ItemType Directory -Path "$run/$Id").FullName
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $step = [pscustomobject][ordered]@{
        id = $Id; status = 'PASS'; reason = $null; detail = $null
        evidence_level = $Evidence; started_utc = [DateTime]::UtcNow.ToString('o')
        seconds = $null; commands = [System.Collections.Generic.List[object]]::new()
        inputs = @(); outputs = @(); child_manifest = $null; child_outcome = $null
    }
    Write-Host "[$Id] Đang chạy..."
    try {
        & $Action
    } catch {
        $step.reason = $_.Exception.Data['regression_reason']
        $step.status = if ($step.reason) { 'BLOCKED' } else { 'FAIL' }
        $step.detail = $_.Exception.Message
        $_ | Out-String | Set-Content -LiteralPath "$stageDir/error.log" -Encoding UTF8
    } finally {
        $step.seconds = [Math]::Round($watch.Elapsed.TotalSeconds, 3)
        $steps.Add($step)
        Write-Host "[$Id] $($step.status) ($($step.seconds) s) $($step.detail)"
    }
}

function Invoke-Firmware([string]$Backend, [string]$Selection) {
    if ($idfStep.status -ne 'PASS') {
        Stop-Blocked 'BLOCKED_TOOLCHAIN' 'ESP-IDF chưa sẵn sàng. Xem bước esp_idf.'
    }
    $python = Find-Tool 'python.exe'
    $case = $stageDir.Replace('\', '/')
    $build = "$case/build"
    $preset = "$fw/sdkconfig.defaults.$Backend"
    Require-Input @("$fw/sdkconfig.defaults", $preset, "$fw/CMakeLists.txt")
    $step.inputs = @(Get-Evidence "$fw/sdkconfig.defaults"; Get-Evidence $preset; Get-Evidence "$fw/CMakeLists.txt")
    $common = @("$idfRoot/tools/idf.py", '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
        '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$preset")
    Invoke-Checked $python 'set-target.log' ($common + @('set-target', 'esp32s3'))
    Invoke-Checked $python 'build.log' ($common + @('build'))
    Invoke-Checked $python 'image-info.log' @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
        "$build/capture_i2s.bin")

    $header = "$build/config/sdkconfig.h"
    $text = Get-Content -LiteralPath $header -Raw -Encoding UTF8
    $selected = [regex]::Matches($text, '(?m)^#define CONFIG_CAPTURE_BACKEND_(\w+) 1\r?$')
    if ($selected.Count -ne 1 -or $selected[0].Groups[1].Value -ne $Selection) {
        throw "Backend sinh ra khác preset $Backend."
    }
    $macros = @('IDF_TARGET_ESP32S3 1', 'ESP_BROWNOUT_DET 1', 'ESP_BROWNOUT_DET_LVL_SEL_3 1',
        'CAPTURE_BCLK_GPIO 4', 'CAPTURE_WS_GPIO 5', 'CAPTURE_SD_GPIO 6',
        'CAPTURE_VBAT_R_TOP_KOHM 160', 'CAPTURE_VBAT_R_BOTTOM_KOHM 51', 'CAPTURE_VBAT_SETTLE_MS 30',
        'CAPTURE_VBAT_STOP_MV 4000', 'CAPTURE_VBAT_WARN_MV 4100')
    if ($Backend -eq 'pcm1808') { $macros += 'CAPTURE_PCM1808_MCLK_GPIO 8' }
    foreach ($macro in $macros) {
        if ($text -notmatch "(?m)^#define CONFIG_$macro\r?$") { throw "Thiếu macro CONFIG_$macro." }
    }
    $step.outputs = @(Get-Evidence "$case/sdkconfig"; Get-Evidence $header; Get-Evidence "$build/capture_i2s.bin")
    $step.detail = "Ảnh ESP32-S3 và cấu hình $Backend đạt."
}

function Invoke-Battery([string]$Backend) {
    $header = "$run/fw_$Backend/build/config/sdkconfig.h"
    if ($firmwareStep.status -ne 'PASS') {
        Stop-Blocked 'BLOCKED_DEPENDENCY' "Cần build preset $Backend đạt trước khi chạy GCC."
    }
    $gcc = Find-Tool 'gcc.exe'
    $sources = @("$fw/main/battery_state.c", "$fw/tests/check_battery_state.c")
    Require-Input $sources
    $step.inputs = @(Get-Evidence $header; $sources | ForEach-Object { Get-Evidence $_ })
    Invoke-Checked $gcc 'gcc-version.log' @('--version')
    $exe = "$stageDir/battery_state.exe"
    Invoke-Checked $gcc 'compile.log' (@('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", '-I', (Split-Path -Parent $header)) + $sources + @('-o', $exe))
    Invoke-Checked $exe 'battery_state.csv'
    $csv = @(Import-Csv -LiteralPath "$stageDir/battery_state.csv" -Encoding UTF8)
    if ($csv.Count -ne 54 -or @($csv | Group-Object case).Count -ne 10 -or
        @($csv | Group-Object case, step).Count -ne 54 -or
        @($csv | Where-Object { $_.status -ne 'PASS' -or $_.expected -ne $_.actual }).Count -ne 0) {
        throw 'Test pin cần đúng 54 bước PASS trong 10 ca.'
    }
    $step.detail = '54/54 bước PASS trong 10 ca.'
}

$envBefore = @{}
Get-ChildItem Env: | ForEach-Object { $envBefore[$_.Name] = $_.Value }
$encodingBefore = [Console]::OutputEncoding
$fatal = $null
$baseline = $null
$releaseBaseline = $null
$branch = $null
$gitStatus = @()
Push-Location -LiteralPath $repo
try {
    [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
    $env:PYTHONIOENCODING = 'utf-8'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONOPTIMIZE = '0'
    $git = Find-Tool 'git.exe'
    $baseline = & $git rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Không đọc được commit HEAD.' }
    $releaseBaseline = & $git rev-parse --verify refs/heads/v2/dual-path
    if ($LASTEXITCODE -ne 0) { $releaseBaseline = $null }
    $branch = & $git rev-parse --abbrev-ref HEAD
    $gitStatus = @(& $git status --porcelain=v1)
    Write-Host "Run: $run"

    Invoke-Step 'dsp' 'SYNTHETIC_TEST' {
        $py = Find-Tool 'py.exe'
        Test-Imports $py @('-3.10') 'numpy, scipy, pytest'
        Invoke-Verifier 'simulation/python/regress_all.py' 'DSP_REGRESSION'
    }
    foreach ($bench in @('bench_v1', 'bench_v2')) {
        Invoke-Step $bench 'SYNTHETIC_TEST' {
            $py = Find-Tool 'py.exe'
            Test-Imports $py @('-3.10') 'numpy, scipy, serial'
            if ($bench -eq 'bench_v1') {
                Invoke-Verifier 'experiments/tools/check_bench.py' 'TOOL_CHECK'
            } else {
                Invoke-Verifier 'experiments/tools/check_bench_v2.py' 'W3_SYNTH' @('--case', 'pcm1808')
            }
        }
    }

    Invoke-Step 'esp_idf' 'TOOL_CHECK' {
        foreach ($entry in @('export.ps1', 'tools/idf.py', 'tools/idf_tools.py', 'tools/activate.py')) {
            if (-not (Test-Path -LiteralPath "$idfRoot/$entry" -PathType Leaf)) {
                Stop-Blocked 'BLOCKED_TOOLCHAIN' "Thiếu ESP-IDF: $idfRoot/$entry"
            }
        }
        $null = Find-Tool 'python.exe'
        $env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
        $env:PIP_CONFIG_FILE = 'nul'
        $env:IDF_PATH = $null
        $activation = [ordered]@{ argv = @("$idfRoot/export.ps1"); log = "$stageDir/activation.log"; exit_code = $null }
        $step.commands.Add($activation)
        $ErrorActionPreference = 'Continue'
        try {
            & "$idfRoot/export.ps1" 2>&1 | ForEach-Object { $_.ToString() } |
                Out-File -LiteralPath $activation.log -Encoding utf8 -ErrorAction Stop
            $activation.exit_code = $LASTEXITCODE
        } catch {
            $_ | Out-String | Add-Content -LiteralPath $activation.log -Encoding UTF8
            Stop-Blocked 'BLOCKED_TOOLCHAIN' 'Kích hoạt ESP-IDF thất bại. Xem activation.log.'
        }
        $ErrorActionPreference = 'Stop'
        $expectedIdf = (Resolve-Path -LiteralPath $idfRoot).Path
        if (-not $env:IDF_PATH -or [IO.Path]::GetFullPath($env:IDF_PATH) -ne $expectedIdf) {
            Stop-Blocked 'BLOCKED_TOOLCHAIN' 'Kích hoạt ESP-IDF không đặt IDF_PATH đúng. Xem activation.log.'
        }
        $python = Find-Tool 'python.exe'
        $xtensa = Find-Tool 'xtensa-esp-elf-gcc.exe'
        $null = Find-Tool 'ninja.exe'
        $null = Find-Tool 'cmake.exe'
        $code = Invoke-Logged $python 'version.log' @("$idfRoot/tools/idf.py", '--version')
        $version = Get-Content -LiteralPath "$stageDir/version.log" -Encoding UTF8 -Raw
        if ($code -ne 0 -or $version -notmatch '(?m)^ESP-IDF v6\.1\.1(?:\s|$)') {
            Stop-Blocked 'BLOCKED_TOOLCHAIN' 'ESP-IDF v6.1.1 không chạy được. Xem version.log.'
        }
        Test-Imports $python @() 'esptool'
        if ((Invoke-Logged $xtensa 'xtensa-version.log' @('--version')) -ne 0) {
            Stop-Blocked 'BLOCKED_TOOLCHAIN' 'Xtensa GCC không chạy được. Xem xtensa-version.log.'
        }
        Invoke-Checked $git 'idf-commit.log' @('-C', $idfRoot, 'rev-parse', 'HEAD')
        $step.detail = $version.Trim()
    }
    $idfStep = $steps[$steps.Count - 1]
    foreach ($backend in @('inmp441', 'pcm1808')) {
        $selection = if ($backend -eq 'inmp441') { 'INMP441' } else { 'ICS40730' }
        Invoke-Step "fw_$backend" 'FIRMWARE_BUILD' { Invoke-Firmware $backend $selection }
        $firmwareStep = $steps[$steps.Count - 1]
        Invoke-Step "battery_$backend" 'SYNTHETIC_TEST' { Invoke-Battery $backend }
    }

    Invoke-Step 'schematic_v1' 'DESIGN_ASSUMPTION' {
        $py = Find-Tool 'py.exe'
        Test-Imports $py @('-3.10') 'sys'
        $null = Find-Tool $kicad
        $null = Find-Tool 'pdftoppm.exe'
        Require-Input @("$mainRepo/flow/wave3/sch-rc_reset.md")
        Require-Input (@('AP2112', 'ESP32-S3-WROOM-1', 'INMP441', 'GCT_USB4105', 'AO3401A') |
            ForEach-Object { "$mainRepo/references/datasheets/$_.pdf" })
        Invoke-Verifier 'hardware/schematic/main/verify.py' 'HW_SCH' @('--case', 'rc_reset')
    }
    Invoke-Step 'schematic_v2' 'TOOL_CHECK' {
        Invoke-Verifier 'hardware/schematic/main/verify.py' 'HW_SCH' @('--case', 'v2_main')
    }
    Invoke-Step 'schematic_v3_dual' 'TOOL_CHECK' {
        Invoke-Verifier 'hardware/schematic/main/verify.py' 'HW_SCH' @('--case', 'v3_dual')
    }
    Invoke-Step 'schematic_analog' 'DESIGN_ASSUMPTION' {
        $script = 'hardware/schematic/cartridge_a1/verify.py'
        Require-Input @($script, 'docs/design/afe/sources.json', "$mainRepo/references/datasheets/JST_XH_eXH.pdf")
        $sources = Get-Content -LiteralPath 'docs/design/afe/sources.json' -Encoding UTF8 -Raw | ConvertFrom-Json
        Require-Input ($sources | Where-Object { $_.revision -in @('DS-000139 / 1.1', 'DS20001685F', 'SLES177B') } |
            ForEach-Object { $_.absolute_path })
        $null = Find-Tool $kicad
        $py = Find-Tool 'py.exe'
        Test-Imports $py @('-3.10') 'pymupdf'
        Invoke-Verifier $script 'V2-W2C'
    }
    Invoke-Step 'adapter' 'TOOL_CHECK' {
        if ($SkipAdapter) { Stop-Blocked 'SKIPPED_BY_REQUEST' 'Bỏ qua theo -SkipAdapter.' }
        $freecad = Find-Tool $freecadPython
        Test-Imports $freecad @() 'FreeCAD, Mesh, Part' 'freecad-imports.log'
        $py = Find-Tool 'py.exe'
        Test-Imports $py @('-3.10') 'numpy, matplotlib'
        $script = 'mechanical/adapter/adapter_build.py'
        $check = 'mechanical/adapter/tools/independent_check.py'
        Require-Input @($script, $check)
        Require-Input (@('FT-801_Matsuyoshi_att_00115788', 'INMP441', 'ICS-40730_DS-000139_Rev1.1', 'JST_XH_eXH') |
            ForEach-Object { "$mainRepo/references/datasheets/$_.pdf" })
        $step.inputs = @(Get-Evidence $script)
        $cadRun = "$stageDir/cad"
        $code = Invoke-Logged $freecad 'build.log' @($script, '--run', $cadRun)
        $m = Get-Content -LiteralPath "$cadRun/manifest.json" -Encoding UTF8 -Raw | ConvertFrom-Json
        if ($code -ne 0 -or $m.outcome -ne 'PASS') { throw 'Build CAD adapter không đạt. Xem build.log.' }
        if ($m.commit -ne $baseline) { throw "Manifest CAD sai commit nguồn: $($m.commit)" }
        Invoke-Checked $py 'render.log' @('-3.10', $script, '--render', $cadRun)
        Invoke-Checked $py 'independent.log' @('-3.10', $check, '--run', $cadRun, '--out', "$stageDir/independent")
        $step.child_outcome = 'PASS'
        $step.detail = 'CAD adapter A-D/A-A/B2 PASS + kiểm độc lập PASS; MG2 CAD_PREVIEW_READY, G0 PENDING_HARDWARE'
    }
    $finalHead = & $git rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $finalHead -ne $baseline) { throw 'HEAD thay đổi trong lúc chạy.' }
} catch {
    $fatal = $_.Exception.Message
    $_ | Out-String | Set-Content -LiteralPath "$run/error.log" -Encoding UTF8
} finally {
    Pop-Location
    [Console]::OutputEncoding = $encodingBefore
    Get-ChildItem Env: | Where-Object { -not $envBefore.ContainsKey($_.Name) } |
        ForEach-Object { [Environment]::SetEnvironmentVariable($_.Name, $null, 'Process') }
    foreach ($name in $envBefore.Keys) {
        [Environment]::SetEnvironmentVariable($name, $envBefore[$name], 'Process')
    }
}

$exitCode = 0
$outcome = 'PASS'
if ($fatal -or ($steps | Where-Object status -eq 'FAIL')) {
    $exitCode = 1
    $outcome = 'FAIL'
} elseif ($steps | Where-Object { $_.status -eq 'BLOCKED' -and $_.reason -ne 'SKIPPED_BY_REQUEST' }) {
    $exitCode = 2
    $outcome = 'BLOCKED'
} elseif ($SkipAdapter) {
    $outcome = 'CONDITIONAL'
}

$columns = @('id', 'status', 'seconds', 'reason', 'detail')
$steps | Select-Object $columns | Export-Csv -LiteralPath "$run/summary.csv" -Encoding UTF8 -NoTypeInformation
$steps | Format-Table $columns -AutoSize -Wrap | Out-Host
$manifest = [ordered]@{
    run_id = Split-Path -Leaf $run; test_id = 'REGRESS'; started_utc = $started.ToString('o')
    finished_utc = [DateTime]::UtcNow.ToString('o'); command = @('powershell.exe', '-NoProfile', '-File', $PSCommandPath)
    tools = @{ PowerShell = $PSVersionTable.PSVersion.ToString() }
    source = @{ worktree = $repo; branch = $branch; git_head = $baseline; v2_dual_path = $releaseBaseline
                git_status = $gitStatus }
    inputs = @(Get-Evidence $PSCommandPath)
    parameters = @{ skip_adapter = [bool]$SkipAdapter; duration_unit = 's' }
    assumptions = @('Dùng các cấu hình V2 mặc định của checkout hiện tại.')
    steps = @($steps.ToArray()); outcome = $outcome; exit_code = $exitCode; error = $fatal
    outputs = @(Get-Evidence "$run/summary.csv"; Get-ChildItem -LiteralPath $run -File -Filter 'error.log' |
        ForEach-Object { Get-Evidence $_.FullName })
    limitations = @('DSP và bench dùng dữ liệu tổng hợp.', 'ERC/netlist và adapter là kiểm CAD.',
        'Đo trên phần cứng và phantom: PENDING_HARDWARE.')
}
if ($SkipAdapter) { $manifest.command += '-SkipAdapter' }
foreach ($step in $steps) {
    $step.outputs += @(Get-ChildItem -LiteralPath "$run/$($step.id)" -File |
        Where-Object { $_.Extension -in @('.log', '.csv') } | ForEach-Object { Get-Evidence $_.FullName })
}
$manifest | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath "$run/manifest.json" -Encoding UTF8
Write-Host "$outcome (exit $exitCode) · $run/manifest.json"
exit $exitCode
