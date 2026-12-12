using System.Diagnostics;
using CommunityToolkit.Maui.Storage;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StethoMonitor.Collections;
using StethoMonitor.Config;
using StethoMonitor.Core.Collections;
using StethoMonitor.Core.Dsp;
using StethoMonitor.Core.Models;
using StethoMonitor.Services.Export;
using StethoMonitor.Services.Transport;

namespace StethoMonitor.ViewModels;

public partial class AuscultationViewModel : ObservableObject
{
    private const int RingCapacitySamples = 16000 * 6; // 6 seconds @ 16 kHz
    private const int MaxLogEntries = 40;

    private readonly StethoMonitorSettings _settings;
    private readonly StethoConnectionManager _connectionManager;
    private readonly IFileSaver _fileSaver;
    private readonly EmailExporter _emailExporter;

    private readonly SosBandpassFilter _primaryFilter;
    private readonly SosBandpassFilter _secondaryFilter;
    private readonly SosBandpassFilter _heartMonitorFilter;
    private readonly HeartRateEstimator _heartRateEstimator = new();

    private readonly object _recordLock = new();
    private readonly List<float> _recordedSamples = new(16000 * 30);
    private DateTimeOffset _recordingStartUtc;
    private readonly Stopwatch _recordingWatch = new();
    private readonly Stopwatch _uiThrottleWatch = Stopwatch.StartNew();

    private int _latestVbatMv;
    private double _latestBpm;

    public AuscultationViewModel(
        StethoMonitorSettings settings,
        StethoConnectionManager connectionManager,
        IFileSaver fileSaver,
        EmailExporter emailExporter)
    {
        _settings = settings;
        _connectionManager = connectionManager;
        _fileSaver = fileSaver;
        _emailExporter = emailExporter;

        _sampleRateHz = settings.Device.DefaultSampleRateHz == 8000 ? 8000 : 16000;
        _selectedSensor = settings.Device.GetDefaultSensorChannel();
        _displayGain = Math.Clamp(settings.Device.DisplayGain, 0.5, 8.0);

        PrimaryBuffer = new RingBuffer(RingCapacitySamples);
        SecondaryBuffer = new RingBuffer(RingCapacitySamples);

        _primaryFilter = new SosBandpassFilter(_selectedMode, _sampleRateHz);
        _secondaryFilter = new SosBandpassFilter(_selectedMode, _sampleRateHz);
        _heartMonitorFilter = new SosBandpassFilter(AuscultationMode.Heart, _sampleRateHz);

        AddLog("Hệ thống sẵn sàng. Chọn chế độ nghe và nhấn Kết nối.");
    }

    public RingBuffer PrimaryBuffer { get; }
    public RingBuffer SecondaryBuffer { get; }

    public BufferedObservableCollection<string> DiagnosticLogs { get; } = new();

    public event Action<float[], int, SignalQuality, SensorChannel, bool>? ProcessedFrameReady;
    public event Action? RecordingSaved;
    public event Func<SensorChannel, Task>? SensorSwitchRequested;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsHeartMode))]
    [NotifyPropertyChangedFor(nameof(IsLungMode))]
    [NotifyPropertyChangedFor(nameof(IsRawMode))]
    [NotifyPropertyChangedFor(nameof(ModeDescription))]
    private AuscultationMode _selectedMode = AuscultationMode.Heart;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsIcs43434Selected))]
    [NotifyPropertyChangedFor(nameof(IsIcs40730Selected))]
    [NotifyPropertyChangedFor(nameof(IsDualSelected))]
    [NotifyPropertyChangedFor(nameof(SensorLabel))]
    private SensorChannel _selectedSensor = SensorChannel.Ics43434Digital;

    [ObservableProperty]
    private int _sampleRateHz = 16000;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(DisplayGainLabel))]
    private double _displayGain = 2.0;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(HardwareGainLabel))]
    private int _hardwareGainDb;

    [ObservableProperty]
    private bool _isLive;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(RecButtonText))]
    [NotifyPropertyChangedFor(nameof(RecStatusText))]
    private bool _isRecording;

    [ObservableProperty]
    private string _recordingTimerText = "00:00";

    [ObservableProperty]
    private string _bpmDisplay = "--";

    [ObservableProperty]
    private string _bpmSubtext = "Đang chờ tín hiệu PCG (20–500 Hz)";

    [ObservableProperty]
    private bool _isBpmValid;

    [ObservableProperty]
    private string _snrDisplay = "-- dB";

    [ObservableProperty]
    private string _rmsDisplay = "-- dBFS";

    [ObservableProperty]
    private string _qualityLabel = "Chờ tín hiệu";

    [ObservableProperty]
    private Color _qualityBgColor = Color.FromArgb("#F8FAFC");

    [ObservableProperty]
    private Color _qualityBorderColor = Color.FromArgb("#E2E8F0");

    [ObservableProperty]
    private Color _qualityTextColor = Color.FromArgb("#475569");

    [ObservableProperty]
    private string _sessionNotes = string.Empty;

    [ObservableProperty]
    private string _exportFeedback = string.Empty;

    [ObservableProperty]
    private bool _isBusyExporting;

    public bool IsHeartMode => SelectedMode == AuscultationMode.Heart;
    public bool IsLungMode => SelectedMode == AuscultationMode.Lung;
    public bool IsRawMode => SelectedMode == AuscultationMode.Raw;

    public bool IsIcs43434Selected => SelectedSensor == SensorChannel.Ics43434Digital;
    public bool IsIcs40730Selected => SelectedSensor == SensorChannel.Ics40730Analog;
    public bool IsDualSelected => SelectedSensor == SensorChannel.Dual;

    public string ModeDescription => SelectedMode switch
    {
        AuscultationMode.Heart => "Tim (20–500 Hz · Butterworth SOS)",
        AuscultationMode.Lung => "Phổi (50–2000 Hz · Butterworth SOS)",
        _ => "Raw (Khử DC ~5 Hz · Toàn dải)"
    };

    public string SensorLabel => SelectedSensor switch
    {
        SensorChannel.Ics40730Analog => "ICS-40730",
        SensorChannel.Dual => "DUAL",
        SensorChannel.Inmp441Legacy => "INMP441",
        _ => "ICS-43434"
    };

    public string DisplayGainLabel => $"x{DisplayGain:F1}";
    public string HardwareGainLabel => $"{(HardwareGainDb >= 0 ? "+" : "")}{HardwareGainDb} dB";
    public string RecButtonText => IsRecording ? "Dừng REC" : "Ghi âm REC";
    public string RecStatusText => IsRecording ? "ĐANG GHI ÂM" : "Sẵn sàng ghi";

    public void ApplySettings(DeviceSettings deviceSettings)
    {
        int newFs = deviceSettings.DefaultSampleRateHz == 8000 ? 8000 : 16000;
        DisplayGain = Math.Clamp(deviceSettings.DisplayGain, 0.5, 8.0);

        if (!IsLive)
        {
            SampleRateHz = newFs;
            SelectedSensor = deviceSettings.GetDefaultSensorChannel();
            ReconfigureFilters(SelectedMode, SampleRateHz);
        }
    }

    public void UpdateDeviceStatus(DeviceStatus status)
    {
        _latestVbatMv = status.VbatMv;
    }

    public void OnConnectionChanged(bool connected)
    {
        MainThread.BeginInvokeOnMainThread(() =>
        {
            IsLive = connected;
            if (!connected)
            {
                if (IsRecording)
                {
                    _ = StopAndSaveRecordingAsync();
                }

                BpmDisplay = "--";
                IsBpmValid = false;
                BpmSubtext = "Đã ngắt kết nối thiết bị";
            }
            else
            {
                PrimaryBuffer.Clear();
                SecondaryBuffer.Clear();
                _heartRateEstimator.Reset();
                ReconfigureFilters(SelectedMode, SampleRateHz);
                BpmSubtext = "Đang phân tích nhịp S1/S2...";
            }
        });
    }

    public void ProcessIncomingFrame(AudioFrame frame)
    {
        if (frame.Samples.Length == 0)
        {
            return;
        }

        int fs = frame.SampleRateHz == 8000 ? 8000 : 16000;
        if (fs != _primaryFilter.SampleRateHz)
        {
            ReconfigureFilters(SelectedMode, fs);
            MainThread.BeginInvokeOnMainThread(() => SampleRateHz = fs);
        }

        float[] filteredPrimary = _primaryFilter.ProcessBlock(frame.Samples);
        PrimaryBuffer.Write(filteredPrimary);

        bool hasSecondary = frame.SecondarySamples is { Length: > 0 };
        if (hasSecondary)
        {
            float[] filteredSecondary = _secondaryFilter.ProcessBlock(frame.SecondarySamples!);
            SecondaryBuffer.Write(filteredSecondary);
        }

        // Feed heart-bandpass samples to HeartRateEstimator
        float[] heartSamples = SelectedMode == AuscultationMode.Heart
            ? filteredPrimary
            : _heartMonitorFilter.ProcessBlock(frame.Samples);
        double bpm = _heartRateEstimator.Update(heartSamples, fs);
        bool bpmValid = _heartRateEstimator.IsValid;
        _latestBpm = bpmValid ? bpm : 0.0;

        // Append to recording buffer if REC is active
        if (IsRecording)
        {
            lock (_recordLock)
            {
                _recordedSamples.AddRange(filteredPrimary);
            }
        }

        SignalQuality quality = SignalQualityMonitor.Evaluate(filteredPrimary);
        ProcessedFrameReady?.Invoke(filteredPrimary, fs, quality, frame.Channel, hasSecondary);

        // Throttle UI telemetry updates to ~4 Hz
        if (_uiThrottleWatch.ElapsedMilliseconds >= 250)
        {
            _uiThrottleWatch.Restart();
            TimeSpan recElapsed = IsRecording ? _recordingWatch.Elapsed : TimeSpan.Zero;

            MainThread.BeginInvokeOnMainThread(() =>
            {
                IsBpmValid = bpmValid;
                BpmDisplay = bpmValid ? $"{bpm:F0}" : "--";
                BpmSubtext = bpmValid
                    ? "S1/S2 Shannon envelope · Ổn định"
                    : "Đang hiệu chuẩn cửa sổ S1/S2...";

                SnrDisplay = $"{quality.EstimatedSnrDb:F1} dB";
                RmsDisplay = $"{quality.RmsDbFs:F1} dBFS";
                ApplyQualityVisuals(quality.QualityLabel);

                if (IsRecording)
                {
                    RecordingTimerText = recElapsed.ToString(@"mm\:ss");
                }
            });
        }
    }

    public void AddLog(string message)
    {
        if (string.IsNullOrWhiteSpace(message))
        {
            return;
        }

        string entry = $"[{DateTime.Now:HH:mm:ss}] {message}";
        MainThread.BeginInvokeOnMainThread(() =>
        {
            DiagnosticLogs.Insert(0, entry);
            while (DiagnosticLogs.Count > MaxLogEntries)
            {
                DiagnosticLogs.RemoveAt(DiagnosticLogs.Count - 1);
            }
        });
    }

    [RelayCommand]
    private async Task SelectModeAsync(string modeName)
    {
        AuscultationMode newMode = modeName switch
        {
            "Lung" => AuscultationMode.Lung,
            "Raw" => AuscultationMode.Raw,
            _ => AuscultationMode.Heart
        };

        if (SelectedMode == newMode)
        {
            return;
        }

        SelectedMode = newMode;
        ReconfigureFilters(newMode, SampleRateHz);
        AddLog($"Chuyển bộ lọc sang chế độ {ModeDescription}.");

        try
        {
            await _connectionManager.SendModeAsync(newMode);
        }
        catch (Exception ex)
        {
            AddLog($"Lỗi gửi lệnh chuyển chế độ: {ex.Message}");
        }
    }

    [RelayCommand]
    private async Task SelectSensorAsync(string sensorKey)
    {
        SensorChannel channel = sensorKey switch
        {
            "ICS40730" => SensorChannel.Ics40730Analog,
            "Dual" => SensorChannel.Dual,
            _ => SensorChannel.Ics43434Digital
        };

        if (SelectedSensor == channel)
        {
            return;
        }

        SelectedSensor = channel;
        AddLog($"Chọn kênh cảm biến: {SensorLabel}.");

        if (SensorSwitchRequested is not null)
        {
            await SensorSwitchRequested.Invoke(channel);
        }
    }

    [RelayCommand]
    private async Task ApplyHardwareGainAsync()
    {
        sbyte gain = (sbyte)Math.Clamp(HardwareGainDb, -12, 24);
        try
        {
            await _connectionManager.SendGainAsync(gain);
            AddLog($"Đã gửi gain thiết bị: {HardwareGainLabel}.");
        }
        catch (Exception ex)
        {
            AddLog($"Lỗi đặt gain thiết bị: {ex.Message}");
        }
    }

    [RelayCommand]
    public async Task ToggleRecordingAsync()
    {
        if (!IsRecording)
        {
            StartRecording();
        }
        else
        {
            await StopAndSaveRecordingAsync();
        }
    }

    public void StartRecording()
    {
        if (IsRecording)
        {
            return;
        }

        lock (_recordLock)
        {
            _recordedSamples.Clear();
        }

        _recordingStartUtc = DateTimeOffset.UtcNow;
        _recordingWatch.Restart();
        RecordingTimerText = "00:00";
        IsRecording = true;
        ExportFeedback = string.Empty;
        AddLog("Bắt đầu ghi âm phiên nghe (PCM16 WAV + JSON sidecar).");
    }

    public async Task StopAndSaveRecordingAsync()
    {
        if (!IsRecording)
        {
            return;
        }

        IsRecording = false;
        _recordingWatch.Stop();

        float[] snapshot;
        lock (_recordLock)
        {
            snapshot = _recordedSamples.ToArray();
        }

        if (snapshot.Length == 0)
        {
            AddLog("Dừng ghi âm: chưa thu được mẫu âm thanh nào.");
            return;
        }

        try
        {
            RecordingMetadata metadata = BuildMetadata(snapshot.Length, _recordingStartUtc);
            SessionExportResult saved = await SessionExporter.SaveRecordingAsync(snapshot, metadata, includeCsvSummary: true);
            ExportFeedback = $"Đã lưu {Path.GetFileName(saved.WavPath)} ({saved.Metadata.DurationSeconds:F1} s)";
            AddLog($"Đã lưu bản ghi: {saved.WavPath}");
            RecordingSaved?.Invoke();
        }
        catch (Exception ex)
        {
            ExportFeedback = $"Lỗi lưu bản ghi: {ex.Message}";
            AddLog(ExportFeedback);
        }
    }

    [RelayCommand]
    public async Task ExportWavAsync()
    {
        if (IsBusyExporting)
        {
            return;
        }

        float[] samples = GetExportableSamples(out DateTimeOffset startUtc);
        if (samples.Length == 0)
        {
            ExportFeedback = "Chưa có dữ liệu âm thanh để xuất WAV.";
            AddLog(ExportFeedback);
            return;
        }

        IsBusyExporting = true;
        try
        {
            RecordingMetadata metadata = BuildMetadata(samples.Length, startUtc);
            FileSaverResult result = await SessionExporter.SaveWavWithFileSaverAsync(_fileSaver, samples, metadata);
            ExportFeedback = result.IsSuccessful
                ? $"Xuất WAV thành công: {result.FilePath}"
                : $"Hủy hoặc lỗi xuất WAV: {result.Exception?.Message ?? "Đã hủy"}";
            AddLog(ExportFeedback);
        }
        catch (Exception ex)
        {
            ExportFeedback = $"Lỗi xuất WAV: {ex.Message}";
            AddLog(ExportFeedback);
        }
        finally
        {
            IsBusyExporting = false;
        }
    }

    [RelayCommand]
    private async Task ExportCsvAsync()
    {
        if (IsBusyExporting)
        {
            return;
        }

        float[] samples = GetExportableSamples(out DateTimeOffset startUtc);
        if (samples.Length == 0)
        {
            ExportFeedback = "Chưa có dữ liệu âm thanh để xuất CSV.";
            return;
        }

        IsBusyExporting = true;
        try
        {
            RecordingMetadata metadata = BuildMetadata(samples.Length, startUtc);
            FileSaverResult result = await SessionExporter.SaveCsvSummaryWithFileSaverAsync(_fileSaver, samples, metadata);
            ExportFeedback = result.IsSuccessful
                ? $"Xuất CSV thành công: {result.FilePath}"
                : "Đã hủy xuất CSV.";
            AddLog(ExportFeedback);
        }
        catch (Exception ex)
        {
            ExportFeedback = $"Lỗi xuất CSV: {ex.Message}";
            AddLog(ExportFeedback);
        }
        finally
        {
            IsBusyExporting = false;
        }
    }

    [RelayCommand]
    private async Task SendEmailAsync()
    {
        if (IsBusyExporting)
        {
            return;
        }

        float[] samples = GetExportableSamples(out DateTimeOffset startUtc);
        if (samples.Length == 0)
        {
            ExportFeedback = "Chưa có dữ liệu âm thanh để gửi Email.";
            return;
        }

        IsBusyExporting = true;
        try
        {
            RecordingMetadata metadata = BuildMetadata(samples.Length, startUtc);
            await _emailExporter.ExportSessionAsync(samples, metadata);
            ExportFeedback = $"Đã gửi WAV + JSON tới {_settings.Smtp.RecipientEmail}.";
            AddLog(ExportFeedback);
        }
        catch (Exception ex)
        {
            ExportFeedback = $"Lỗi gửi Email: {ex.Message}";
            AddLog(ExportFeedback);
        }
        finally
        {
            IsBusyExporting = false;
        }
    }

    [RelayCommand]
    private void ClearLogs()
    {
        DiagnosticLogs.Clear();
    }

    private float[] GetExportableSamples(out DateTimeOffset startUtc)
    {
        lock (_recordLock)
        {
            if (_recordedSamples.Count > 0)
            {
                startUtc = _recordingStartUtc != default ? _recordingStartUtc : DateTimeOffset.UtcNow;
                return _recordedSamples.ToArray();
            }
        }

        int count = PrimaryBuffer.Count;
        if (count <= 0)
        {
            startUtc = DateTimeOffset.UtcNow;
            return Array.Empty<float>();
        }

        float[] latest = new float[count];
        int copied = PrimaryBuffer.CopyLatest(latest);
        startUtc = DateTimeOffset.UtcNow - TimeSpan.FromSeconds((double)copied / Math.Max(1, SampleRateHz));
        return copied == latest.Length ? latest : latest[..copied];
    }

    private RecordingMetadata BuildMetadata(int sampleCount, DateTimeOffset startUtc)
    {
        string sessionId = $"stetho_{DateTime.Now:yyyyMMdd_HHmmss}";
        int fs = SampleRateHz > 0 ? SampleRateHz : 16000;
        return new RecordingMetadata(
            SessionId: sessionId,
            StartedUtc: startUtc,
            DurationSeconds: (double)sampleCount / fs,
            SampleRateHz: fs,
            Sensor: SensorLabel,
            Mode: SelectedMode.ToString(),
            Transport: _connectionManager.CurrentTransportType.ToString(),
            TotalSamples: sampleCount,
            VbatMv: _latestVbatMv,
            EstimatedBpm: _latestBpm,
            Notes: SessionNotes?.Trim() ?? string.Empty);
    }

    private void ReconfigureFilters(AuscultationMode mode, int fs)
    {
        int normalizedFs = fs == 8000 ? 8000 : 16000;
        _primaryFilter.Configure(mode, normalizedFs);
        _secondaryFilter.Configure(mode, normalizedFs);
        _heartMonitorFilter.Configure(AuscultationMode.Heart, normalizedFs);
    }

    private void ApplyQualityVisuals(string label)
    {
        if (string.Equals(label, "Good", StringComparison.OrdinalIgnoreCase))
        {
            QualityLabel = "Tín hiệu tốt (Good)";
            QualityBgColor = Color.FromArgb("#F0FDF4");
            QualityBorderColor = Color.FromArgb("#BBF7D0");
            QualityTextColor = Color.FromArgb("#16A34A");
        }
        else if (string.Equals(label, "Clipping", StringComparison.OrdinalIgnoreCase))
        {
            QualityLabel = "Quá biên độ (Clipping)";
            QualityBgColor = Color.FromArgb("#F1F5F9");
            QualityBorderColor = Color.FromArgb("#94A3B8");
            QualityTextColor = Color.FromArgb("#0F172A");
        }
        else
        {
            QualityLabel = "Tín hiệu yếu (Low Signal)";
            QualityBgColor = Color.FromArgb("#F8FAFC");
            QualityBorderColor = Color.FromArgb("#E2E8F0");
            QualityTextColor = Color.FromArgb("#475569");
        }
    }
}
