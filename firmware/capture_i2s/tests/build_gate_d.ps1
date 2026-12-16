param(
    [Parameter(Mandatory = $true)]
    [string]$Run,
    # Tương thích lệnh M-W1. Gate mặc định build đủ sáu preset.
    [switch]$Dual,
    [string[]]$Presets = @('ics43434', 'inmp441', 'pcm1808', 'bench_ft2r', 'dual', 'ble')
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
$allowedPresets = @('ics43434', 'inmp441', 'pcm1808', 'bench_ft2r', 'dual', 'ble')
foreach ($preset in $Presets) {
    if ($allowedPresets -notcontains $preset) {
        throw "Preset khong hop le: $preset"
    }
}

$sourcePaths = @('firmware/capture_i2s', 'experiments/tools/dual_capture.py',
    'experiments/tools/check_dual_capture.py', 'experiments/tools/check_pcm1808_pins.py',
    'hardware/handoff/08_pin_map_icd.md')
$sourceFiles = git -C $repo ls-files --cached --others --exclude-standard -- @sourcePaths | Sort-Object -Unique
$inputs = [ordered]@{}
foreach ($source in $sourceFiles) {
    $sourceFull = "$repo/$source"
    if (Test-Path -LiteralPath $sourceFull -PathType Leaf) {
        $inputs[$source] = (Get-FileHash -LiteralPath $sourceFull).Hash.ToLowerInvariant()
    }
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

function Test-BatteryHost($caseDir, $buildDir, [bool]$expectBypass) {
    Invoke-Logged gcc "$caseDir/battery-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", '-I', "$buildDir/config", "$fw/main/battery_state.c",
        "$fw/tests/check_battery_state.c", '-o', "$caseDir/battery_state.exe")
    Invoke-Logged "$caseDir/battery_state.exe" "$caseDir/battery_state.csv" @()
    $rows = @(Import-Csv -LiteralPath "$caseDir/battery_state.csv")
    $normal = @($rows | Where-Object expected -ne 'BYPASS')
    $bench = @($rows | Where-Object expected -eq 'BYPASS')
    $expectedBenchRows = if ($expectBypass) { 14 } else { 0 }
    if ($normal.Count -ne 54 -or $bench.Count -ne $expectedBenchRows -or
            @($rows | Where-Object { $_.status -ne 'PASS' -or $_.actual -ne $_.expected }).Count -ne 0) {
        throw "Ket qua test VBAT sai tai: $caseDir"
    }
}

function Invoke-Gate {
    Invoke-Logged python "$runPath/idf-version.log" @($idf, '--version')
    Invoke-Logged python "$runPath/python-version.log" @('--version')
    Invoke-Logged xtensa-esp-elf-gcc "$runPath/xtensa-version.log" @('--version')
    Invoke-Logged gcc "$runPath/gcc-version.log" @('--version')
    Invoke-Logged git "$runPath/idf-commit.log" @('-C', $env:IDF_PATH, 'rev-parse', 'HEAD')

    Write-Host 'Gate D - host DSP SOS unit test'
    $dspDir = "$runPath/dsp"
    New-Item -ItemType Directory -Path $dspDir | Out-Null
    Invoke-Logged gcc "$dspDir/dsp-sos-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", "$fw/main/dsp_sos.c", "$fw/tests/check_dsp_sos.c",
        '-o', "$dspDir/check_dsp_sos.exe", '-lm')
    Invoke-Logged "$dspDir/check_dsp_sos.exe" "$dspDir/dsp-sos-test.log" @()
    $dspOut = Get-Content -LiteralPath "$dspDir/dsp-sos-test.log" -Raw
    if ($dspOut -notmatch 'ALL DSP SOS TESTS PASSED') {
        throw 'Test host DSP SOS khong dat'
    }

    if ($Presets -contains 'dual') {
        Write-Host 'Gate D - dual USB'
        $case = "$runPath/dual"
        New-Item -ItemType Directory -Path $case | Out-Null
        $build = "$case/build"
        $common = @($idf, '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
            '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.dual")
        Invoke-Logged python "$case/set-target.log" ($common + @('set-target', 'esp32s3'))
        Invoke-Logged python "$case/build.log" ($common + @('build'))
        $config = Get-Content -LiteralPath "$build/config/sdkconfig.h" -Raw
        foreach ($macro in @('CAPTURE_BACKEND_DUAL 1', 'CAPTURE_DUAL_DIGITAL_ICS43434 1',
                'CAPTURE_ICS43434_WARMUP_BLOCKS 16', 'CAPTURE_BCLK_GPIO 4', 'CAPTURE_WS_GPIO 5',
                'CAPTURE_SD_GPIO 6', 'CAPTURE_PCM1808_MCLK_GPIO 8', 'CAPTURE_PCM1808_CHANNEL 0',
                'CAPTURE_DUAL_DIN2_GPIO 21', 'CAPTURE_PCM1808_SETTLING_MS 5000', 'ESP_CONSOLE_UART_NUM 0', 'ESP_CONSOLE_SECONDARY_NONE 1',
                'ESP_BROWNOUT_DET 1')) {
            if ($config -notmatch "(?m)^#define CONFIG_$macro\r?$") {
                throw "Thieu CONFIG_$macro trong preset dual"
            }
        }
        $defaults = Get-Content -LiteralPath "$fw/sdkconfig.defaults.dual" -Raw
        $din = [regex]::Match($defaults, '(?m)^CONFIG_CAPTURE_DUAL_DIN2_GPIO=(\d+)\r?$')
        if (!$din.Success -or $config -notmatch "(?m)^#define CONFIG_CAPTURE_DUAL_DIN2_GPIO $($din.Groups[1].Value)\r?$" -or
                $config -match '(?m)^#define CONFIG_(CAPTURE_VBAT_BENCH_BYPASS|CAPTURE_BACKEND_ICS43434|CAPTURE_BACKEND_INMP441|CAPTURE_BACKEND_ICS40730|CAPTURE_BACKEND_BLE|BT_ENABLED) 1\r?$') {
            throw 'Kconfig dual khong khop preset hoac chon sai backend'
        }
        Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
            "$build/capture_i2s.bin")
        Invoke-Logged xtensa-esp-elf-nm "$case/backend-symbols.log" @('--defined-only', "$build/capture_i2s.elf")
        $symbols = Get-Content -LiteralPath "$case/backend-symbols.log" -Raw
        foreach ($name in @('capture_dual_start', 'capture_dual_read', 'capture_dual_close',
                'capture_dual_encode', 'usb_serial_jtag_write_bytes')) {
            if ($symbols -notmatch "(?m) T $name\r?$") {
                throw "Thieu $name trong ELF firmware dual"
            }
        }
        $components = "$env:IDF_PATH/components"
        Invoke-Logged gcc "$case/encoder-fixture-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
            '-I', "$fw/main", '-I', "$build/config", '-I', "$components/esp_common/include",
            '-I', "$components/esp_rom/include", "$fw/main/capture_dual_wire.c",
            "$fw/tests/dual_wire_fixture.c", '-o', "$case/dual_wire_fixture.exe")
        Invoke-Logged "$case/dual_wire_fixture.exe" "$case/encoder-fixture.log" @("$case/encoder-fixture.wire")
        $dualCheckScript = "$repo/experiments/tools/check_dual_capture.py"
        if (Test-Path -LiteralPath $dualCheckScript) {
            Invoke-Logged python "$case/dual-host.log" @($dualCheckScript, $case)
        } else {
            'SKIPPED: standalone firmware worktree (experiments/tools/check_dual_capture.py not present)' |
                Out-File -Encoding utf8 "$case/dual-host.log"
        }
    }

    if ($Presets -contains 'ble') {
        Write-Host 'Gate D - ble'
        $case = "$runPath/ble"
        New-Item -ItemType Directory -Path $case | Out-Null
        $build = "$case/build"
        $common = @($idf, '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
            '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.ble")
        Invoke-Logged python "$case/set-target.log" ($common + @('set-target', 'esp32s3'))
        Invoke-Logged python "$case/build.log" ($common + @('build'))
        $config = Get-Content -LiteralPath "$build/config/sdkconfig.h" -Raw
        foreach ($macro in @('CAPTURE_BACKEND_BLE 1', 'CAPTURE_ICS43434_WARMUP_BLOCKS 16',
                'CAPTURE_BLE_DIGITAL_ICS43434 1', 'CAPTURE_BCLK_GPIO 4', 'CAPTURE_WS_GPIO 5',
                'CAPTURE_SD_GPIO 6', 'BT_ENABLED 1', 'BT_NIMBLE_ENABLED 1',
                'BT_NIMBLE_ATT_PREFERRED_MTU 247', 'BT_NIMBLE_MAX_CONNECTIONS 1',
                'ESP_CONSOLE_UART_NUM 0', 'ESP_BROWNOUT_DET 1', 'ESP_BROWNOUT_DET_LVL_SEL_3 1',
                'CAPTURE_VBAT_GPIO 1', 'CAPTURE_VBAT_R_TOP_KOHM 160', 'CAPTURE_VBAT_R_BOTTOM_KOHM 51',
                'CAPTURE_VBAT_SETTLE_MS 30', 'CAPTURE_VBAT_STOP_MV 4000', 'CAPTURE_VBAT_WARN_MV 4100')) {
            if ($config -notmatch "(?m)^#define CONFIG_$macro\r?$") {
                throw "Thieu CONFIG_$macro trong preset ble"
            }
        }
        if ($config -match '(?m)^#define CONFIG_CAPTURE_(VBAT_BENCH_BYPASS|BACKEND_ICS43434|BACKEND_INMP441|BACKEND_ICS40730|BACKEND_DUAL) 1\r?$') {
            throw 'Kconfig ble bat sai backend hoac VBAT bypass'
        }
        Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
            "$build/capture_i2s.bin")
        Invoke-Logged xtensa-esp-elf-nm "$case/backend-symbols.log" @('--defined-only', "$build/capture_i2s.elf")
        $symbols = Get-Content -LiteralPath "$case/backend-symbols.log" -Raw
        foreach ($name in @('ble_stetho_init', 'ble_stetho_send_audio', 'ble_stetho_send_status',
                'dsp_pipeline_init', 'dsp_pipeline_process_i2s32_to_pcm16', 'battery_adc_init',
                'battery_start', 'battery_update')) {
            if ($symbols -notmatch "(?m) T $name\r?$") {
                throw "Thieu $name trong ELF firmware ble"
            }
        }
        Test-BatteryHost $case $build $false
    }

    # PCB v1: backend đơn stream qua USB Serial-JTAG (GPIO17/UART1 không ra chân).
    $singleBackends = @('ics43434', 'inmp441', 'pcm1808', 'bench_ft2r')
    foreach ($backend in $singleBackends) {
        if ($Presets -notcontains $backend) {
            continue
        }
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
        $expectedBackendMacro = switch ($backend) {
            'ics43434' { 'CAPTURE_BACKEND_ICS43434 1' }
            'inmp441'  { 'CAPTURE_BACKEND_INMP441 1' }
            default    { 'CAPTURE_BACKEND_ICS40730 1' }
        }
        $requiredMacros = @($expectedBackendMacro, 'CAPTURE_STREAM_USB_SERIAL_JTAG 1',
            'ESP_CONSOLE_UART_NUM 0', 'ESP_CONSOLE_SECONDARY_NONE 1', 'ESP_BROWNOUT_DET 1',
            'ESP_BROWNOUT_DET_LVL_SEL_3 1', 'CAPTURE_VBAT_GPIO 1', 'CAPTURE_VBAT_R_TOP_KOHM 160',
            'CAPTURE_VBAT_R_BOTTOM_KOHM 51', 'CAPTURE_VBAT_SETTLE_MS 30', 'CAPTURE_VBAT_STOP_MV 4000',
            'CAPTURE_VBAT_WARN_MV 4100')
        if ($backend -eq 'ics43434') {
            $requiredMacros += 'CAPTURE_ICS43434_WARMUP_BLOCKS 16'
        }
        if ($backend -in @('pcm1808', 'bench_ft2r')) {
            $requiredMacros += 'CAPTURE_PCM1808_DIN_GPIO 21', 'CAPTURE_PCM1808_MCLK_GPIO 8'
        }
        if ($backend -eq 'pcm1808') {
            # PCB v1 (R1 = 10k): settling 5 s theo SIM2-A.
            $requiredMacros += 'CAPTURE_PCM1808_SETTLING_MS 5000'
        }
        foreach ($macro in $requiredMacros) {
            if ($config -notmatch "(?m)^#define CONFIG_$macro\r?$") {
                throw "Thieu CONFIG_$macro trong preset $backend"
            }
        }
        if ($config -match '(?m)^#define CONFIG_BT_ENABLED 1\r?$') {
            throw "BT_ENABLED khong duoc bat trong preset $backend"
        }
        Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
            "$build/capture_i2s.bin")
        Invoke-Logged xtensa-esp-elf-nm "$case/backend-symbols.log" @('--defined-only', "$build/capture_i2s.elf")
        $symbols = Get-Content -LiteralPath "$case/backend-symbols.log" -Raw
        if ($symbols -notmatch '(?m) T usb_serial_jtag_write_bytes\r?$' -or $symbols -match '(?m) T uart_driver_install\r?$') {
            throw "Backend $backend khong stream qua USB Serial-JTAG"
        }
        Test-BatteryHost $case $build $bypass
        Invoke-Logged gcc "$case/capture-fixture-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
            '-I', "$fw/main", '-I', "$build/config", "$fw/main/capture_profile.c",
            "$fw/tests/capture_fixture.c", '-o', "$case/capture_fixture.exe")
        Invoke-Logged "$case/capture_fixture.exe" "$case/capture-fixture.log" @("$case/capture_fixture.bin")
    }

    $pinCheckScript = "$repo/experiments/tools/check_pcm1808_pins.py"
    $pinMapDoc = "$repo/hardware/handoff/08_pin_map_icd.md"
    if (($Presets -contains 'pcm1808') -and (Test-Path -LiteralPath $pinCheckScript) -and (Test-Path -LiteralPath $pinMapDoc)) {
        Invoke-Logged python "$runPath/pcm1808-pin-map.json" @($pinCheckScript,
            $pinMapDoc, "$fw/sdkconfig.defaults.pcm1808", "$runPath/pcm1808/sdkconfig")
    }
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
        'dsp/dsp-sos*.log',
        '*/set-target.log','*/build.log','*/image-info.log','*/build/capture_i2s.bin',
        '*/build/config/sdkconfig.h','*/battery_state.csv','*/capture_fixture.bin',
        'dual/encoder-fixture*.log','dual/encoder-fixture.wire','dual/dual-host*',
        '*/backend-symbols.log'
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
        parameters = [ordered]@{ target = 'esp32s3'; presets = $Presets;
            din2_gpio = 21; nominal_fs_hz = 16000; nominal_bclk_hz = 1024000; nominal_mclk_hz = 4096000;
            samples_per_frame = 256; build_jobs = $env:IDF_PY_BUILD_JOBS; ccache_basedir = $env:CCACHE_BASEDIR;
            ccache_nohashdir = $env:CCACHE_NOHASHDIR }
        outputs = $outputs
        outcome = $outcome
        failure = $failure
        limitations = 'PENDING_HARDWARE: GPIO, clocks, power, DMA, USB, BLE RF and alignment require bench capture.'
    } | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 "$runPath/manifest.json"
}
