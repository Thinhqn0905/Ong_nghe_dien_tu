param(
    [Parameter(Mandatory = $true)]
    [string]$Run,
    # Tương thích lệnh M-W1. Gate hiện luôn build cả bốn preset.
    [switch]$Dual
)

$ErrorActionPreference = 'Stop'
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
$env:PYTHONIOENCODING = 'utf-8'
. E:\Espressif\esp-idf-v6.1.1\export.ps1

$fw = (Resolve-Path "$PSScriptRoot/..").Path.Replace('\', '/')
$runPath = (Resolve-Path -LiteralPath $Run).Path.Replace('\', '/')
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'
$repo = (Resolve-Path "$fw/../..").Path.Replace('\', '/')
$started = [DateTime]::UtcNow.ToString('o')
if (Get-ChildItem -LiteralPath $runPath -Force) {
    throw 'Gate D can thu muc run moi va rong'
}
$sourcePaths = @('firmware/capture_i2s', 'experiments/tools/dual_capture.py',
    'experiments/tools/check_dual_capture.py', 'experiments/tools/check_pcm1808_pins.py',
    'hardware/handoff/08_pin_map_icd.md')
$sourceFiles = git -C $repo ls-files --cached --others --exclude-standard -- @sourcePaths | Sort-Object -Unique
$inputs = [ordered]@{}
foreach ($source in $sourceFiles) {
    $inputs[$source] = (Get-FileHash -LiteralPath "$repo/$source").Hash.ToLowerInvariant()
}
$commit = git -C $repo rev-parse HEAD
$outcome = 'FAIL'
$failure = $null

function Invoke-Logged($program, $log, $arguments) {
    $ErrorActionPreference = 'Continue'
    "$program $($arguments -join ' ')" | Add-Content "$runPath/commands.txt"
    & $program @arguments 2>&1 | Out-File -Encoding utf8 $log
    if ($LASTEXITCODE -ne 0) {
        Get-Content $log -Tail 25
        throw "$program exited with $LASTEXITCODE"
    }
}

function Invoke-Gate {
    Invoke-Logged python "$runPath/idf-version.log" @($idf, '--version')
    Invoke-Logged python "$runPath/python-version.log" @('--version')
    Invoke-Logged xtensa-esp-elf-gcc "$runPath/xtensa-version.log" @('--version')
    Invoke-Logged gcc "$runPath/gcc-version.log" @('--version')
    Invoke-Logged git "$runPath/idf-commit.log" @('-C', $env:IDF_PATH, 'rev-parse', 'HEAD')

    Write-Host 'Gate D - dual USB'
    $case = "$runPath/dual"
    New-Item -ItemType Directory -Path $case | Out-Null
    $build = "$case/build"
    $common = @($idf, '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
        '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.dual")
    Invoke-Logged python "$case/set-target.log" ($common + @('set-target', 'esp32s3'))
    Invoke-Logged python "$case/build.log" ($common + @('build'))
    $config = Get-Content -LiteralPath "$build/config/sdkconfig.h" -Raw
    foreach ($macro in @('CAPTURE_BACKEND_DUAL 1', 'CAPTURE_BCLK_GPIO 4', 'CAPTURE_WS_GPIO 5',
            'CAPTURE_SD_GPIO 6', 'CAPTURE_PCM1808_MCLK_GPIO 8', 'CAPTURE_PCM1808_CHANNEL 0',
            'CAPTURE_DUAL_DIN2_GPIO 21', 'ESP_CONSOLE_UART_NUM 0', 'ESP_CONSOLE_SECONDARY_NONE 1',
            'ESP_BROWNOUT_DET 1')) {
        if ($config -notmatch "(?m)^#define CONFIG_$macro\r?$") {
            throw "Thieu CONFIG_$macro trong preset dual"
        }
    }
    $defaults = Get-Content -LiteralPath "$fw/sdkconfig.defaults.dual" -Raw
    $din = [regex]::Match($defaults, '(?m)^CONFIG_CAPTURE_DUAL_DIN2_GPIO=(\d+)\r?$')
    if (!$din.Success -or $config -notmatch "(?m)^#define CONFIG_CAPTURE_DUAL_DIN2_GPIO $($din.Groups[1].Value)\r?$" -or
            $config -match '(?m)^#define CONFIG_CAPTURE_(VBAT_BENCH_BYPASS|BACKEND_INMP441|BACKEND_ICS40730) 1\r?$') {
        throw 'Kconfig dual khong khop preset hoac chon backend V2'
    }
    Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
        "$build/capture_i2s.bin")
    Invoke-Logged xtensa-esp-elf-nm "$case/backend-symbols.log" @('--defined-only', "$build/capture_i2s.elf")
    $symbols = Get-Content -LiteralPath "$case/backend-symbols.log" -Raw
    foreach ($name in @('capture_dual_start', 'capture_dual_read', 'capture_dual_close',
            'capture_dual_encode', 'usb_serial_jtag_write_bytes')) {
        if ($symbols -notmatch "(?m) T $name\r?$") {
            throw "Thieu $name trong ELF firmware"
        }
    }
    $components = "$env:IDF_PATH/components"
    Invoke-Logged gcc "$case/encoder-fixture-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", '-I', "$build/config", '-I', "$components/esp_common/include",
        '-I', "$components/esp_rom/include", "$fw/main/capture_dual_wire.c",
        "$fw/tests/dual_wire_fixture.c", '-o', "$case/dual_wire_fixture.exe")
    Invoke-Logged "$case/dual_wire_fixture.exe" "$case/encoder-fixture.log" @("$case/encoder-fixture.wire")
    Invoke-Logged python "$case/dual-host.log" @("$repo/experiments/tools/check_dual_capture.py", $case)

    foreach ($backend in @('inmp441', 'pcm1808', 'bench_ft2r')) {
        Write-Host "Gate D - $backend"
        $case = "$runPath/$backend"
        New-Item -ItemType Directory -Path $case | Out-Null
        $build = "$case/build"
        $common = @($idf, '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
            '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.$backend")
        Invoke-Logged python "$case/set-target.log" ($common + @('set-target', 'esp32s3'))
        Invoke-Logged python "$case/build.log" ($common + @('build'))
        $config = Get-Content -LiteralPath "$build/config/sdkconfig.h" -Raw
        $bypass = $config -match '(?m)^#define CONFIG_CAPTURE_VBAT_BENCH_BYPASS 1\r?$'
        if ($bypass -ne ($backend -eq 'bench_ft2r')) {
            throw "VBAT bypass sai preset: $backend"
        }
        foreach ($macro in @('ESP_CONSOLE_UART_NUM 0', 'ESP_BROWNOUT_DET 1', 'ESP_BROWNOUT_DET_LVL_SEL_3 1',
                'CAPTURE_VBAT_GPIO 1', 'CAPTURE_VBAT_R_TOP_KOHM 160', 'CAPTURE_VBAT_R_BOTTOM_KOHM 51',
                'CAPTURE_VBAT_SETTLE_MS 30', 'CAPTURE_VBAT_STOP_MV 4000', 'CAPTURE_VBAT_WARN_MV 4100')) {
            if ($config -notmatch "(?m)^#define CONFIG_$macro\r?$") {
                throw "Thieu CONFIG_$macro trong preset $backend"
            }
        }
        Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
            "$build/capture_i2s.bin")
        Invoke-Logged gcc "$case/battery-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
            '-I', "$fw/main", '-I', "$build/config", "$fw/main/battery_state.c",
            "$fw/tests/check_battery_state.c", '-o', "$case/battery_state.exe")
        Invoke-Logged "$case/battery_state.exe" "$case/battery_state.csv" @()
        $rows = @(Import-Csv -LiteralPath "$case/battery_state.csv")
        $normal = @($rows | Where-Object expected -ne 'BYPASS')
        $bench = @($rows | Where-Object expected -eq 'BYPASS')
        $expectedBenchRows = if ($bypass) { 14 } else { 0 }
        if ($normal.Count -ne 54 -or $bench.Count -ne $expectedBenchRows -or
                @($rows | Where-Object { $_.status -ne 'PASS' -or $_.actual -ne $_.expected }).Count -ne 0) {
            throw "Ket qua test VBAT sai preset: $backend"
        }
        Invoke-Logged gcc "$case/capture-fixture-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
            '-I', "$fw/main", '-I', "$build/config", "$fw/main/capture_profile.c",
            "$fw/tests/capture_fixture.c", '-o', "$case/capture_fixture.exe")
        Invoke-Logged "$case/capture_fixture.exe" "$case/capture-fixture.log" @("$case/capture_fixture.bin")
    }

    Invoke-Logged python "$runPath/pcm1808-pin-map.json" @("$fw/../../experiments/tools/check_pcm1808_pins.py",
        "$fw/../../hardware/handoff/08_pin_map_icd.md", "$fw/sdkconfig.defaults.pcm1808",
        "$runPath/pcm1808/sdkconfig")

}

try {
    Invoke-Gate
    $outcome = 'PASS'
} catch {
    $failure = $_.Exception.Message
    throw
} finally {
    $outputs = [ordered]@{}
    $patterns = 'commands.txt','*-version.log','idf-commit.log','pcm1808-pin-map.json',
        '*/set-target.log','*/build.log','*/image-info.log','*/build/capture_i2s.bin',
        '*/build/config/sdkconfig.h','*/battery_state.csv','*/capture_fixture.bin',
        'dual/encoder-fixture*.log','dual/encoder-fixture.wire','dual/dual-host*','dual/backend-symbols.log'
    foreach ($pattern in $patterns) {
        foreach ($file in Get-ChildItem -Path "$runPath/$pattern" -File -ErrorAction SilentlyContinue | Sort-Object FullName) {
            $relative = $file.FullName.Substring($runPath.Length + 1).Replace('\', '/')
            $outputs[$relative] = (Get-FileHash -LiteralPath $file.FullName).Hash.ToLowerInvariant()
        }
    }
    $versions = [ordered]@{}
    foreach ($file in Get-ChildItem -Path "$runPath/*-version.log","$runPath/idf-commit.log" -File -ErrorAction SilentlyContinue) {
        $versions[$file.BaseName] = @(Get-Content -LiteralPath $file.FullName)[0]
    }
    [ordered]@{
        run_id = Split-Path -Leaf $runPath
        test_id = 'M-W2-D'
        started_utc = $started
        command = "$PSCommandPath -Run $runPath"
        evidence_level = @('FIRMWARE_BUILD', 'TOOL_CHECK', 'SYNTHETIC_TEST')
        source_commit = $commit
        tool_versions = $versions
        inputs = $inputs
        parameters = [ordered]@{ target = 'esp32s3'; presets = @('inmp441','pcm1808','bench_ft2r','dual');
            din2_gpio = 21; nominal_fs_hz = 16000; nominal_bclk_hz = 1024000; nominal_mclk_hz = 4096000;
            samples_per_frame = 256; build_jobs = $env:IDF_PY_BUILD_JOBS; ccache_basedir = $env:CCACHE_BASEDIR;
            ccache_nohashdir = $env:CCACHE_NOHASHDIR }
        outputs = $outputs
        outcome = $outcome
        failure = $failure
        limitations = 'PENDING_HARDWARE: GPIO, clocks, power, DMA, USB and alignment require bench capture.'
    } | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 "$runPath/manifest.json"
}
