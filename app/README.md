# StethoMonitor (.NET 8 MAUI)

Ứng dụng đa nền tảng (.NET 8 MAUI cho **Windows**, **Android**, **iOS**) giám sát, lọc DSP, phân tích phổ FFT và ghi âm ống nghe điện tử **ESP32-S3** hỗ trợ **BLE GATT**, **USB Serial / UART (I2S2–I2S5)** và **chế độ mô phỏng thời gian thực (Simulated)**.

## 1. Kiến trúc tổng thể

```text
app/
├── StethoMonitor.sln
├── src/
│   ├── StethoMonitor.Core/          # Thư viện .NET 8 thuần (không phụ thuộc UI)
│   │   ├── Models/                  # AuscultationMode, SensorChannel, AudioFrame, DeviceStatus, SpectrumSnapshot, SignalQuality, RecordingMetadata
│   │   ├── Contracts/               # BleStethoContract (UUID + gói lệnh 4B + PCM16), WireProtocolDecoder (I2S2..I2S5 + IEEE CRC32), IStethoTransport
│   │   ├── Collections/             # RingBuffer thread-safe không cấp phát mới
│   │   ├── Dsp/                     # SosBandpassFilter (Butterworth DF-II Transposed 16k/8k), FftSpectrumAnalyzer (Radix-2 + Hann), HeartRateEstimator (Shannon + S1/S2), SignalQualityMonitor
│   │   └── Audio/                   # WavFileWriter (PCM16 mono chuẩn RIFF)
│   └── StethoMonitor/               # Ứng dụng .NET 8 MAUI (MVVM + SkiaSharp 60 fps)
│       ├── Config/                  # StethoMonitorSettings, PreferencesSettingsStore, appsettings.json
│       ├── Services/Transport/      # SimulatedStethoTransport, BleStethoTransport, SerialStethoTransport (Windows), StethoConnectionManager
│       ├── Services/Export/         # SessionExporter (WAV + JSON + CSV), EmailExporter (MailKit SMTP)
│       ├── ViewModels/              # MainViewModel, AuscultationViewModel, SpectrumViewModel, RecordingsViewModel, SettingsViewModel
│       ├── Views/Controls/          # AcousticWaveformView (60 fps), AcousticSpectrumView (Log 20–2000 Hz)
│       ├── Views/                   # MainPage, AuscultationView, SpectrumView, RecordingsView, SettingsPage
│       └── Resources/Styles/        # Colors.xaml & Styles.xaml (White + Red/Blue/Green)
└── tests/
    └── StethoMonitor.Tests/         # Kiểm thử đơn vị xUnit cho DSP, FFT, giao thức và WAV
```

## 2. Hệ thống màu y tế (Pure White + 3 màu nhấn Red / Blue / Green)

Giao diện tuân thủ nền trắng lâm sàng kết hợp 3 màu nhấn có ngữ nghĩa rõ ràng trong `Resources/Styles/Colors.xaml`:

| Vai trò | Mã màu chính | Nền dịu (`Soft`) | Viền (`Border`) | Ngữ nghĩa sử dụng |
| :--- | :---: | :---: | :---: | :--- |
| **Nền chính (White)** | `#FFFFFF` | `#F8FAFC` (Card) | `#E2E8F0` | Nền ứng dụng, giấy vẽ sóng PCG/FFT, chữ tối `#0F172A` / phụ `#475569` |
| **Đỏ (Red)** | `#E11D48` | `#FFF1F2` | `#FECDD3` | Chế độ Tim (`20–500 Hz`), sóng PCG tim, thẻ nhịp tim BPM & S1/S2, nút/trạng thái ghi âm REC, cảnh báo pin yếu `WARN/STOP`, vùng suy giảm `20–60 Hz` |
| **Xanh dương (Blue)** | `#0284C7` | `#F0F9FF` | `#BAE6FD` | Chế độ Phổi (`50–2000 Hz`), đường phổ FFT thời gian thực, nút kết nối BLE/USB & tab điều hướng, huy hiệu cảm biến `ICS-43434` |
| **Xanh lá (Green)** | `#16A34A` | `#F0FDF4` | `#BBF7D0` | Trạng thái Đã kết nối, pin tốt (`> 4.1 V`), chất lượng tín hiệu/SNR tốt, nút xuất WAV, kênh so sánh `ICS-40730` Analog / Dual, đỉnh tần số FFT |

## 3. Tóm tắt giao thức BLE GATT & USB Serial

### BLE GATT (`BleStethoContract`)
- **Tên thiết bị mặc định**: `StethoMonitor-S3`
- **Service UUID**: `57E70001-0000-1000-8000-00805F9B34FB`
- **Control Characteristic (`57E70002-...`, Write)**: gói lệnh 4 byte:
  - `START`: `[0x01, mode(0=Raw,1=Heart,2=Lung), rate(0=16k,1=8k), sensor(0=ICS43434,1=ICS40730,2=Dual)]`
  - `STOP`: `[0x02, 0x00, 0x00, 0x00]`
  - `SET_MODE`: `[0x03, mode, 0x00, 0x00]`
  - `SET_GAIN`: `[0x04, gainDb_i8 (-12..+24), 0x00, 0x00]`
  - `REQ_STATUS`: `[0x05, 0x00, 0x00, 0x00]`
- **Audio Characteristic (`57E70003-...`, Notify)**: `seq_u32_le (4B) | sample_index_u32_le (4B) | PCM16_LE[]`
- **Status Characteristic (`57E70004-...`, Read/Notify)**: JSON UTF-8 (`sensor`, `mode`, `fs`, `enc`, `vbat_mv`, `vbat_state`, `seq`, `drops`, `clip`, `mtu`)

### USB Serial / UART (`WireProtocolDecoder` — Windows)
- Mặc định `921600 baud` (cấu hình cổng COM trong trang Cài đặt).
- Hỗ trợ giải mã khung nhị phân `I2S2`, `I2S3`, `I2S4`, `I2S5` với kiểm tra toàn vẹn `IEEE CRC32` (cả kênh đơn `ICS-43434` / `ICS-40730` và đồng bộ `Dual`).

## 4. Lệnh kiểm thử và biên dịch

### Chạy kiểm thử đơn vị (`StethoMonitor.Tests`)
```powershell
dotnet test "tests\StethoMonitor.Tests\StethoMonitor.Tests.csproj"
```

### Biên dịch bản Windows Desktop (`net8.0-windows10.0.19041.0`)
```powershell
dotnet build "src\StethoMonitor\StethoMonitor.csproj" -f net8.0-windows10.0.19041.0
```

### Biên dịch bản Android (`net8.0-android`)
```powershell
dotnet build "src\StethoMonitor\StethoMonitor.csproj" -f net8.0-android
```
