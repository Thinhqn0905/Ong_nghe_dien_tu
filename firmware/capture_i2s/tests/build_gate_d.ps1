param(
    [Parameter(Mandatory = $true)]
    [string]$Run
)

$ErrorActionPreference = 'Stop'
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$env:PIP_CONFIG_FILE = 'nul'
$env:PYTHONIOENCODING = 'utf-8'
. E:\Espressif\esp-idf-v6.1.1\export.ps1

$fw = (Resolve-Path "$PSScriptRoot/..").Path.Replace('\', '/')
$runPath = (Resolve-Path -LiteralPath $Run).Path.Replace('\', '/')
$idf = Join-Path $env:IDF_PATH 'tools/idf.py'

function Invoke-Logged($program, $log, $arguments) {
    $ErrorActionPreference = 'Continue'
    "$program $($arguments -join ' ')" | Add-Content "$runPath/commands.txt"
    & $program @arguments 2>&1 | Out-File -Encoding utf8 $log
    if ($LASTEXITCODE -ne 0) {
        Get-Content $log -Tail 25
        throw "$program exited with $LASTEXITCODE"
    }
}

Invoke-Logged python "$runPath/idf-version.log" @($idf, '--version')
Invoke-Logged python "$runPath/python-version.log" @('--version')
Invoke-Logged xtensa-esp-elf-gcc "$runPath/xtensa-version.log" @('--version')
Invoke-Logged gcc "$runPath/gcc-version.log" @('--version')
Invoke-Logged git "$runPath/idf-commit.log" @('-C', $env:IDF_PATH, 'rev-parse', 'HEAD')

foreach ($backend in @('inmp441', 'pcm1808')) {
    Write-Host "Gate D - $backend"
    $case = "$runPath/$backend"
    New-Item -ItemType Directory -Path $case | Out-Null
    $build = "$case/build"
    $common = @($idf, '-C', $fw, '-B', $build, '-D', "SDKCONFIG=$case/sdkconfig",
        '-D', "SDKCONFIG_DEFAULTS=$fw/sdkconfig.defaults;$fw/sdkconfig.defaults.$backend")
    Invoke-Logged python "$case/set-target.log" ($common + @('set-target', 'esp32s3'))
    Invoke-Logged python "$case/build.log" ($common + @('build'))
    Invoke-Logged python "$case/image-info.log" @('-m', 'esptool', '--chip', 'esp32s3', 'image-info',
        "$build/capture_i2s.bin")
    Invoke-Logged gcc "$case/battery-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", '-I', "$build/config", "$fw/main/battery_state.c",
        "$fw/tests/check_battery_state.c", '-o', "$case/battery_state.exe")
    Invoke-Logged "$case/battery_state.exe" "$case/battery_state.csv" @()
    Invoke-Logged gcc "$case/capture-fixture-build.log" @('-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-I', "$fw/main", '-I', "$build/config", "$fw/main/capture_profile.c",
        "$fw/tests/capture_fixture.c", '-o', "$case/capture_fixture.exe")
    Invoke-Logged "$case/capture_fixture.exe" "$case/capture-fixture.log" @("$case/capture_fixture.bin")
}

Invoke-Logged python "$runPath/pcm1808-pin-map.json" @("$fw/../../experiments/tools/check_pcm1808_pins.py",
    "$fw/../../hardware/handoff/08_pin_map_icd.md", "$fw/sdkconfig.defaults.pcm1808",
    "$runPath/pcm1808/sdkconfig")
