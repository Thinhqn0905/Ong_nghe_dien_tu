# StethoMonitor (.NET 8 MAUI)

Ứng dụng di động đa nền tảng (.NET 8 MAUI nhắm chính tới **Android** và **iOS**, hỗ trợ kiểm thử nhanh & USB Serial trên **Windows**) giám sát, lọc DSP, phân tích phổ FFT, ghi âm và phát lại WAV cho ống nghe điện tử **ESP32-S3** qua **BLE GATT**, **USB Serial / UART (I2S2–I2S5)** và **chế độ mô phỏng thời gian thực (Simulated)**.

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
│       ├── Services/Audio/          # IAudioPlaybackService, WavAudioPlaybackService (Android MediaPlayer, iOS AVAudioPlayer+AVAudioSession, Windows WinMM MCI)
│       ├── Services/Transport/      # SimulatedStethoTransport, BleStethoTransport, SerialStethoTransport (Windows), StethoConnectionManager
│       ├── Services/Export/         # SessionExporter (WAV + JSON + CSV), EmailExporter (MailKit 5.1 SMTP)
│       ├── ViewModels/              # MainViewModel, AuscultationViewModel, SpectrumViewModel, RecordingsViewModel, SettingsViewModel
│       ├── Views/Controls/          # AcousticWaveformView (60 fps), AcousticSpectrumView (Log 20–2000 Hz), RecordingWaveformPreviewView
│       ├── Views/                   # MainPage, AuscultationView, SpectrumView, RecordingsView, SettingsPage (Mobile-First 360–430 pt + iOS SafeArea)
│       └── Resources/Styles/        # Colors.xaml & Styles.xaml (White + Blue / Green / Navy)
└── tests/
    └── StethoMonitor.Tests/         # Kiểm thử đơn vị xUnit cho DSP, FFT, giao thức và WAV
```

## 2. Hệ thống màu y tế (Pure White + Clinical Blue / Vital Green / Navy Slate — không dùng màu đỏ)

Giao diện tuân thủ nền trắng lâm sàng dịu mắt kết hợp hai màu nhấn chính **Xanh dương** và **Xanh lục** cùng **Navy/Xám trung tính** trong `Resources/Styles/Colors.xaml`:

| Vai trò | Mã màu chính | Nền dịu (`Soft`) | Viền (`Border`) | Ngữ nghĩa sử dụng |
| :--- | :---: | :---: | :---: | :--- |
| **Nền chính (White)** | `#FFFFFF` | `#F8FAFC` (Card) | `#E2E8F0` | Nền ứng dụng, giấy vẽ sóng PCG/FFT, chữ tối `#0F172A` / phụ `#475569` |
| **Xanh dương (Blue)** | `#0284C7` | `#F0F9FF` | `#BAE6FD` | Chế độ Tim (`20–500 Hz`), sóng PCG tim, thẻ nhịp tim BPM & S1/S2, đường phổ FFT, nút kết nối BLE & tab điều hướng, huy hiệu cảm biến `ICS-43434` |
| **Xanh lá (Green)** | `#16A34A` | `#F0FDF4` | `#BBF7D0` | Chế độ Phổi (`50–2000 Hz`), trạng thái Đã kết nối, pin khỏe (`> 4,1 V`), chất lượng tín hiệu/SNR tốt, nút xuất WAV, kênh so sánh `ICS-40730` Analog / Dual, đỉnh tần số FFT |
| **Navy / Xám (Slate)** | `#0F172A` | `#F1F5F9` | `#CBD5E1` | Trạng thái ghi âm REC, chế độ Raw, vùng tham chiếu roll-off `20–60 Hz`, nút phụ (Xóa/Mặc định) |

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

## 4. Lệnh kiểm thử và biên dịch (Android / iOS / Windows)

### Chạy kiểm thử đơn vị (`StethoMonitor.Tests`, 32/32 PASS)
```powershell
dotnet test "tests\StethoMonitor.Tests\StethoMonitor.Tests.csproj"
```

### Biên dịch bản Android APK (`net8.0-android`)
Yêu cầu Android SDK (JDK 17 + workload `maui-android` 8.0.100). Nếu máy chưa tải Android SDK, chạy bước cài đặt 1 lần trước:
```powershell
dotnet build "src\StethoMonitor\StethoMonitor.csproj" -t:InstallAndroidDependencies -f net8.0-android -p:AndroidSdkDirectory="C:\Android\Sdk" -p:AcceptAndroidSDKLicenses=true
dotnet build "src\StethoMonitor\StethoMonitor.csproj" -f net8.0-android -c Release -p:AndroidSdkDirectory="C:\Android\Sdk"
```

### Biên dịch bản iOS (`net8.0-ios`)
Chạy trên macOS có Xcode (hoặc qua Visual Studio Pair-to-Mac từ Windows):
```bash
dotnet build src/StethoMonitor/StethoMonitor.csproj -f net8.0-ios -c Release
```

### Biên dịch & chạy kiểm thử nhanh trên Windows (`net8.0-windows10.0.19041.0`)
```powershell
dotnet build "src\StethoMonitor\StethoMonitor.csproj" -f net8.0-windows10.0.19041.0
dotnet run --project "src\StethoMonitor\StethoMonitor.csproj" -f net8.0-windows10.0.19041.0
```

> **Tính năng chuyên biệt Android/iOS:**
> - **Mobile-First Portrait (`360–430 pt`):** Header 2 dòng với thanh pill cuộn ngang, lưới 2×3 cho KPI FFT, form Cài đặt xếp dọc chuẩn HIG/Material, `ios:Page.UseSafeArea="True"`, nút chạm ≥ `44 pt`, chạm nhanh badge `Simulated`/`Ble` để đổi nguồn tức thì.
> - **Quyền BLE chuẩn nền tảng:** Tự xin `BLUETOOTH_SCAN` (`neverForLocation`) / `BLUETOOTH_CONNECT` (Android 12+), fallback `ACCESS_FINE_LOCATION` (Android ≤ 11), khai báo `NSBluetoothAlwaysUsageDescription` & `UIBackgroundModes` (`bluetooth-central`, `audio`) trong `Info.plist`.
> - **Phát lại WAV nguyên bản:** `Android.Media.MediaPlayer` trên Android, `AVAudioPlayer` kèm `AVAudioSessionCategory.Playback` trên iOS, `winmm.dll` MCI trên Windows.
