# Cài ESP-IDF v6.1.1 cho ESP32-S3, toàn bộ trên ổ E (ổ C gần đầy)
$ErrorActionPreference = 'Stop'
$env:IDF_TOOLS_PATH = 'E:\Espressif\tools'
$idf = 'E:\Espressif\esp-idf-v6.1.1'
New-Item -ItemType Directory -Force E:\Espressif | Out-Null
if (-not (Test-Path "$idf\.git")) {
  git clone -b v6.1.1 --depth 1 --recursive --shallow-submodules https://github.com/espressif/esp-idf.git $idf
  if ($LASTEXITCODE) { throw "git clone failed" }
}
& "$idf\install.ps1" esp32s3
if ($LASTEXITCODE) { throw "install.ps1 failed" }
# Kiểm tra: kích hoạt môi trường và in version
. "$idf\export.ps1"
idf.py --version
