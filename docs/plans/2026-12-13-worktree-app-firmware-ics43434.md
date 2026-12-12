# Kế hoạch triển khai Worktree `firmware` (ICS-43434 + BLE) & `app` (StethoMonitor .NET MAUI)

**Mục tiêu:** Cô lập hoàn toàn hai worktree theo chức năng (`firmware` và `app`), chuyển cảm biến MEMS số sang **TDK InvenSense ICS-43434** trên firmware (giữ tương thích legacy INMP441 + thêm BLE GATT/SOS DSP theo §9.2), và xây dựng ứng dụng đa nền tảng **.NET 8 MAUI `StethoMonitor`** từ template `E:\PROJECTS\MedTech_Device\PulseMonitor` với cấu trúc thư mục chuẩn chỉ, nền trắng phối 3 màu chủ đạo **Đỏ (`#E11D48`) – Xanh dương (`#0284C7`) – Lục (`#16A34A`)**.

**Kiến trúc tổng thể:**
- **Cô lập Worktree:** Dùng `extensions.worktreeConfig=true` + `sparse-checkout --no-cone`:
  - `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware` (nhánh `firmware`) → chỉ chứa `firmware/`.
  - `E:/PROJECTS/ongnghe/ong_nghe_wt/app` (nhánh `app`) → chỉ chứa `app/`.
- **Hợp đồng giao tiếp chung (Firmware ↔ App):**
  - **BLE GATT Service (`57E70001-0000-1000-8000-00805F9B34FB`):**
    - `57E70002` Control (Write/WriteNR): `[cmd:u8][arg0:u8][arg1:u8][arg2:u8]` (`0x01` Start `[mode, fs_opt, sensor]`, `0x02` Stop, `0x03` SetMode, `0x04` SetGainDb, `0x05` StatusReq).
    - `57E70003` Audio (Notify): `seq_u32_le (4B) | sample_index_u32_le (4B) | PCM16_LE[]`, tự thích ứng `ATT_MTU - 3` (không hardcode 20B; với MTU 247 → 236B = 118 mẫu PCM16).
    - `57E70004` Status (Read/Notify): UTF-8 JSON (`sensor`, `mode`, `fs`, `enc`, `vbat_mv`, `vbat_state`, `seq`, `drops`, `clip`, `mtu`).
  - **USB Serial / UART Wire (`I2S2`–`I2S5`):**
    - `sensor_id = 3` (`CAPTURE_ICS43434`), `adc_mpn = "ICS43434"` (8 byte); giữ `1 = INMP441`, `2 = ICS-40730/PCM1808`.
- **Hệ màu UI (App `StethoMonitor`):**
  - Nền chính: Trắng tinh `#FFFFFF` (bề mặt phụ `#F8FAFC`, viền `#E2E8F0`).
  - Đỏ `#E11D48` (nền nhẹ `#FFF1F2`): Chế độ Tim (`Heart 20–500 Hz`), sóng PCG, nhịp tim BPM / S1-S2, trạng thái ghi âm REC, cảnh báo pin yếu.
  - Xanh dương `#0284C7` (nền nhẹ `#F0F9FF`): Chế độ Phổi (`Lung 50–2000 Hz`), phổ tần FFT/PSD, kết nối BLE/USB, kênh số **ICS-43434**.
  - Lục `#16A34A` (nền nhẹ `#F0FDF4`): Trạng thái kết nối OK, pin khỏe (`> 4,1 V`), chất lượng tín hiệu SNR đạt, xuất WAV/CSV/Email, kênh đối chiếu analog **ICS-40730**.

---

## Phân rã cấu trúc thư mục chuẩn

### 1. Worktree `firmware` (`E:/PROJECTS/ongnghe/ong_nghe_wt/firmware`)
```text
firmware/
├── README.md                              # Hướng dẫn build/test ICS-43434, PCM1808, Dual, BLE
└── capture_i2s/
    ├── CMakeLists.txt
    ├── sdkconfig.defaults                 # Chung (8MB flash, UART0 console, brownout 2.98V)
    ├── sdkconfig.defaults.ics43434        # Preset mặc định mới: ICS-43434 I2S single (UART1)
    ├── sdkconfig.defaults.inmp441         # Preset legacy hồi quy INMP441
    ├── sdkconfig.defaults.pcm1808         # Preset analog ICS-40730 + PCM1808
    ├── sdkconfig.defaults.bench_ft2r      # Preset bench bypass FT-2R
    ├── sdkconfig.defaults.dual            # Preset V3 Dual USB CDC (mặc định ICS-43434 + PCM1808)
    ├── sdkconfig.defaults.ble             # Preset BLE GATT NimBLE + SOS DSP (ICS-43434)
    ├── main/
    │   ├── CMakeLists.txt
    │   ├── Kconfig.projbuild              # Thêm CAPTURE_BACKEND_ICS43434, CAPTURE_BACKEND_BLE, tùy chọn dual ICS-43434/INMP441
    │   ├── capture_format.h               # Thêm CAPTURE_ICS43434=3, cấu trúc frame I2S2..I2S4
    │   ├── capture_profile.c              # Profile ICS-43434 ("ICS43434", warmup 32 block / cấu hình) + INMP441 + PCM1808
    │   ├── capture_backend.h / .c         # Driver I2S std 24-in-32 Philips stereo, lọc slot trái
    │   ├── capture.c                      # App single capture UART1 + giám sát VBAT
    │   ├── capture_dual.h / .c            # App dual I2S0 master + I2S1 slave (ICS-43434 + PCM1808)
    │   ├── capture_dual_wire.h / .c       # Frame I2S5 128B header hỗ trợ sensor_id=3 ("ICS43434")
    │   ├── capture_dual_app.c             # App dual USB Serial-JTAG
    │   ├── dsp_sos.h / .c                 # Bộ lọc Butterworth SOS causal (Heart 20-500Hz, Lung 50-2000Hz) + DC block + 2:1 decimate
    │   ├── ble_stetho.h / .c              # NimBLE GATT server (57E70001..0004), MTU động, packet framing §9.2
    │   ├── capture_ble_app.c              # App BLE streaming: I2S ICS-43434 -> SOS DSP -> PCM16 -> BLE Notify + VBAT
    │   ├── battery_adc.h / .c
    │   └── battery_state.h / .c
    └── tests/
        ├── build_gate_d.ps1               # Build + verify tự chủ trong worktree (chạy tất cả preset + host C tests)
        ├── capture_fixture.c              # Sinh fixture cho ICS-43434 / INMP441 / PCM1808 / FT-2R
        ├── dual_wire_fixture.c            # Sinh fixture I2S5 cho ICS-43434 + PCM1808
        ├── check_battery_state.c          # Unit test VBAT state machine
        └── check_dsp_sos.c                # Unit test SOS Butterworth (Heart/Lung/Raw/Decimate/Saturation)
```

### 2. Worktree `app` (`E:/PROJECTS/ongnghe/ong_nghe_wt/app`)
```text
app/
├── README.md                              # Kiến trúc, bảng màu, hướng dẫn build/test Windows & Android
├── StethoMonitor.sln
├── src/
│   ├── StethoMonitor.Core/                # Pure .NET 8 class library (không phụ thuộc UI → unit test nhanh)
│   │   ├── StethoMonitor.Core.csproj
│   │   ├── Contracts/
│   │   │   ├── BleStethoContract.cs       # UUIDs 57E70001..0004, lệnh Control, parser Audio/Status
│   │   │   ├── WireProtocolDecoder.cs     # Giải mã binary I2S2..I2S5 (hỗ trợ ICS-43434, INMP441, ICS-40730)
│   │   │   └── IStethoTransport.cs        # Giao diện kết nối chung (BLE / Serial / Simulated)
│   │   ├── Models/
│   │   │   ├── AuscultationMode.cs        # Heart (20-500Hz), Lung (50-2000Hz), Raw (20-4000Hz)
│   │   │   ├── SensorChannel.cs           # ICS43434_Digital, ICS40730_Analog, Dual
│   │   │   ├── AudioFrame.cs              # Timestamp, Sequence, SampleIndex, Samples float[]/short[], Channel
│   │   │   ├── DeviceStatus.cs            # Sensor, Mode, Fs, VbatMv, VbatState, Drops, Clip, Mtu
│   │   │   ├── SpectrumSnapshot.cs        # Frequencies, MagnitudesDb, BandEnergies (20-60, 60-500, 500-2000)
│   │   │   └── RecordingMetadata.cs       # JSON sidecar metadata theo chuẩn output contract
│   │   ├── Collections/
│   │   │   └── RingBuffer.cs              # Lock-free/thread-safe circular float ring buffer cho 60fps canvas
│   │   ├── Dsp/
│   │   │   ├── SosBandpassFilter.cs       # Butterworth order-2 (4-pole) SOS causal khớp dsp/stetho_dsp/filters.py
│   │   │   ├── FftSpectrumAnalyzer.cs     # Cooley-Tukey Radix-2 FFT + Hann window + dBFS + band energies
│   │   │   ├── HeartRateEstimator.cs      # Shannon energy envelope + peak S1/S2 -> BPM & signal quality
│   │   │   └── SignalQualityMonitor.cs    # RMS dBFS, Crest factor, Clipping count, SNR estimate
│   │   └── Audio/
│   │       └── WavFileWriter.cs           # Ghi chuẩn RIFF PCM16 mono 16kHz/8kHz + đọc lại cho playback
│   └── StethoMonitor/                     # .NET 8 MAUI App (Windows + Android + iOS)
│       ├── StethoMonitor.csproj
│       ├── MauiProgram.cs
│       ├── App.xaml / App.xaml.cs
│       ├── Config/
│       │   ├── AppSettings.cs
│       │   ├── PreferencesSettingsStore.cs
│       │   └── appsettings.json
│       ├── Collections/
│       │   └── BufferedObservableCollection.cs
│       ├── Services/
│       │   ├── Transport/
│       │   │   ├── BleStethoTransport.cs          # Plugin.BLE GATT 57E70001..0004 + MTU 247
│       │   │   ├── SerialStethoTransport.desktop.cs # Windows USB CDC/UART binary I2S2..I2S5
│       │   │   ├── SimulatedStethoTransport.cs    # Bộ phát tín hiệu tim S1/S2 & phổi chân thực để demo
│       │   │   └── StethoConnectionManager.cs
│       │   └── Export/
│       │       ├── SessionExporter.cs             # Lưu WAV + JSON metadata + CSV phân tích
│       │       └── EmailExporter.cs               # MailKit gửi báo cáo + đính kèm
│       ├── ViewModels/
│       │   ├── MainViewModel.cs
│       │   ├── AuscultationViewModel.cs
│       │   ├── SpectrumViewModel.cs
│       │   ├── RecordingsViewModel.cs
│       │   └── SettingsViewModel.cs
│       ├── Views/
│       │   ├── MainPage.xaml / .cs
│       │   ├── Controls/
│       │   │   ├── AcousticWaveformView.cs        # SkiaSharp 60fps: lưới y tế trắng, trace Đỏ/Xanh/Lục
│       │   │   └── AcousticSpectrumView.cs        # SkiaSharp phổ log-freq 20Hz-2kHz đánh dấu vùng 20-60Hz
│       │   ├── AuscultationView.xaml / .cs        # Màn chính: Mode Tim/Phổi/Raw, Waveform, BPM, VBAT, REC
│       │   ├── SpectrumView.xaml / .cs            # Phân tích phổ FFT, năng lượng 3 băng tần, ICS-43434 telemetry
│       │   ├── RecordingsView.xaml / .cs          # Danh sách bản ghi WAV, chi tiết metadata, Export
│       │   └── SettingsPage.xaml / .cs            # BLE/Serial/Demo, Sensor ICS-43434/ICS-40730, Fs, Gain, SMTP
│       ├── Resources/
│       │   ├── Styles/Colors.xaml                 # Bảng màu chuẩn: White + Red (#E11D48) + Blue (#0284C7) + Green (#16A34A)
│       │   ├── Styles/Styles.xaml
│       │   ├── AppIcon/appicon.png
│       │   └── Images/logo.svg                    # Logo ống nghe điện tử phối Đỏ/Xanh/Lục
│       └── Platforms/                             # Android, iOS, Windows
└── tests/
    └── StethoMonitor.Tests/
        ├── StethoMonitor.Tests.csproj
        ├── SosBandpassFilterTests.cs
        ├── FftSpectrumAnalyzerTests.cs
        ├── ProtocolDecoderTests.cs
        ├── HeartRateEstimatorTests.cs
        └── WavFileWriterTests.cs
```

---

## Kế hoạch Fan-Out Workflow (`run_workflow`)

Thực thi song song theo **3 Phase** (fan-out tối đa không xung đột tệp):

### Phase 1 — Fan-out Song Song (4 Agent độc lập)
1. **Agent FW-1 (`Firmware ICS-43434 Core`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware`:
   - Cập nhật `Kconfig.projbuild`, `capture_format.h`, `capture_profile.c`, `capture_dual.h/.c`, `capture_dual_wire.h/.c`, `sdkconfig.defaults.ics43434`, `sdkconfig.defaults.dual`, `tests/capture_fixture.c`, `tests/dual_wire_fixture.c`.
   - Đảm bảo `CAPTURE_ICS43434 = 3` (`adc_mpn = "ICS43434"`) là mặc định số mới, giữ `CAPTURE_INMP441 = 1` không vỡ hồi quy.
2. **Agent FW-2 (`Firmware BLE + SOS DSP`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware`:
   - Tạo `main/dsp_sos.h/.c`, `main/ble_stetho.h/.c`, `main/capture_ble_app.c`, `sdkconfig.defaults.ble`, `tests/check_dsp_sos.c`.
   - Tích hợp NimBLE GATT (`57E70001..0004`), lọc SOS Heart/Lung causal, decimate 2:1 (8 kHz fallback), bảo vệ VBAT D31–D36.
3. **Agent APP-1 (`App Core, DSP & Tests`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/app`:
   - Tạo `StethoMonitor.sln`, `src/StethoMonitor.Core/` (Contracts, Models, RingBuffer, SosBandpassFilter, FftSpectrumAnalyzer, HeartRateEstimator, SignalQualityMonitor, WavFileWriter) và `tests/StethoMonitor.Tests/` (xUnit đầy đủ).
4. **Agent APP-2 (`App MAUI Transport, Services & Platforms`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/app`:
   - Tạo `src/StethoMonitor/StethoMonitor.csproj`, `Config/`, `Collections/`, `Services/Transport/` (BLE, Serial desktop, Simulated S1/S2+Lung), `Services/Export/`, `Platforms/` (copy & chuẩn hóa từ `PulseMonitor`), `Resources/AppIcon/` & `Resources/Images/logo.svg`.

### Phase 2 — Tích hợp & Thiết kế UI (2 Agent song song)
5. **Agent FW-3 (`Firmware Integration & Gate D`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/firmware`:
   - Hợp nhất `main/CMakeLists.txt`, `tests/build_gate_d.ps1`, `firmware/README.md`; chạy biên dịch ESP-IDF (`ics43434`, `inmp441`, `pcm1808`, `bench_ft2r`, `dual`, `ble`) và host C unit tests (`gcc -Werror`).
6. **Agent APP-3 (`App MAUI ViewModels & White/RGB UI`)** — làm việc trong `E:/PROJECTS/ongnghe/ong_nghe_wt/app`:
   - Tạo `Resources/Styles/Colors.xaml`, `Styles.xaml`, `App.xaml/.cs`, `MauiProgram.cs`, toàn bộ `ViewModels/` và `Views/` (bao gồm `AcousticWaveformView`, `AcousticSpectrumView` bằng SkiaSharp 60fps trên nền trắng phối Đỏ `#E11D48` – Xanh dương `#0284C7` – Lục `#16A34A`), và `app/README.md`.

### Phase 3 — Kiểm chứng & Đóng gói (Coordinator)
- Chạy `dotnet test` trên `app/tests/StethoMonitor.Tests` và `dotnet build` cho `StethoMonitor` (`net8.0-windows10.0.19041.0` & kiểm tra `net8.0-android`).
- Xác nhận kết quả build ESP-IDF và host C tests ở worktree `firmware`.
- Kiểm tra tính cô lập hai worktree (`git status`, danh sách thư mục không lẫn lộn).
- Commit gọn gàng trên từng nhánh (`firmware`, `app`) và cập nhật `STATUS.md`, `SESSION_STATE.md`.
