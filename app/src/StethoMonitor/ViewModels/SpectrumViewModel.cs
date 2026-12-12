using System.Diagnostics;
using CommunityToolkit.Mvvm.ComponentModel;
using StethoMonitor.Core.Collections;
using StethoMonitor.Core.Dsp;
using StethoMonitor.Core.Models;

namespace StethoMonitor.ViewModels;

public partial class SpectrumViewModel : ObservableObject
{
    private const int FftSize = 2048;

    private readonly RingBuffer _fftRing = new(FftSize * 2);
    private readonly FftSpectrumAnalyzer _analyzer = new(FftSize);
    private readonly float[] _scratch = new float[FftSize];
    private readonly Stopwatch _refreshWatch = Stopwatch.StartNew();

    private volatile int _sampleRateHz = 16000;

    [ObservableProperty]
    private SpectrumSnapshot? _currentSnapshot;

    [ObservableProperty]
    private string _subLowBandText = "-- dBFS";

    [ObservableProperty]
    private string _heartBandText = "-- dBFS";

    [ObservableProperty]
    private string _lungBandText = "-- dBFS";

    [ObservableProperty]
    private string _peakFrequencyText = "-- Hz";

    [ObservableProperty]
    private string _rmsDbFsText = "-- dBFS";

    [ObservableProperty]
    private string _peakDbFsText = "-- dBFS";

    [ObservableProperty]
    private string _clipCountText = "0";

    [ObservableProperty]
    private string _packetDropsText = "0";

    [ObservableProperty]
    private string _mtuText = "-- B";

    [ObservableProperty]
    private string _activeSensorSpecText = "ICS-43434 (Digital MEMS · I2S 24-bit · Roll-off < 60 Hz)";

    [ObservableProperty]
    private string _sensorComparisonNote =
        "Lưu ý kỹ thuật: Vùng tô xám 20–60 Hz là vùng suy giảm tự nhiên của mic số ICS-43434; chuyển sang ICS-40730 hoặc Dual để so sánh dải siêu trầm S1/S3/S4.";

    public void IngestProcessedFrame(
        float[] samples,
        int sampleRateHz,
        SignalQuality quality,
        SensorChannel channel,
        bool isDual)
    {
        if (samples.Length == 0)
        {
            return;
        }

        _sampleRateHz = sampleRateHz == 8000 ? 8000 : 16000;
        _fftRing.Write(samples);

        // Update FFT snapshot at 10 Hz (every 100 ms)
        if (_refreshWatch.ElapsedMilliseconds < 100)
        {
            return;
        }

        _refreshWatch.Restart();

        int copied = _fftRing.CopyLatest(_scratch);
        if (copied < 256)
        {
            return;
        }

        SpectrumSnapshot snap = _analyzer.Compute(_scratch.AsSpan(0, copied), _sampleRateHz);

        string specText = channel switch
        {
            SensorChannel.Ics40730Analog => "ICS-40730 (Analog MEMS + AFE + PCM1808 · Phẳng tới 20 Hz)",
            SensorChannel.Dual => "DUAL (ICS-43434 Digital vs ICS-40730 Analog đồng bộ)",
            SensorChannel.Inmp441Legacy => "INMP441 (Digital MEMS Legacy · I2S)",
            _ => "ICS-43434 (Digital MEMS · I2S 24-bit · Roll-off < 60 Hz)"
        };

        string compareNote = isDual || channel == SensorChannel.Dual
            ? "Chế độ Dual đang hoạt động: Phổ FFT hiển thị kênh chính (ICS-43434), so sánh trực quan biên độ siêu trầm 20–60 Hz với đường xanh lá ICS-40730 ở tab Nghe trực tiếp."
            : channel == SensorChannel.Ics40730Analog
                ? "Kênh Analog ICS-40730 bảo toàn năng lượng vùng 20–60 Hz (đỉnh S1/S3/S4 rõ nét hơn so với mic số ICS-43434)."
                : "Vùng tô xám 20–60 Hz là vùng suy giảm tự nhiên của mic số ICS-43434; chuyển sang ICS-40730 hoặc Dual để đánh giá dải siêu trầm.";

        MainThread.BeginInvokeOnMainThread(() =>
        {
            CurrentSnapshot = snap;
            SubLowBandText = $"{snap.Bands.SubLow20To60Db:F1} dBFS";
            HeartBandText = $"{snap.Bands.Heart60To500Db:F1} dBFS";
            LungBandText = $"{snap.Bands.Lung500To2000Db:F1} dBFS";
            PeakFrequencyText = snap.PeakFrequencyHz > 0.1 ? $"{snap.PeakFrequencyHz:F1} Hz" : "-- Hz";
            RmsDbFsText = $"{quality.RmsDbFs:F1} dBFS";
            PeakDbFsText = $"{quality.PeakDbFs:F1} dBFS";
            ActiveSensorSpecText = specText;
            SensorComparisonNote = compareNote;
        });
    }

    public void UpdateDeviceStatus(DeviceStatus status)
    {
        MainThread.BeginInvokeOnMainThread(() =>
        {
            ClipCountText = status.ClipCount.ToString();
            PacketDropsText = status.Drops.ToString();
            MtuText = status.Mtu > 0 ? $"{status.Mtu} B" : "USB/SIM";
        });
    }

    public void Reset()
    {
        _fftRing.Clear();
        MainThread.BeginInvokeOnMainThread(() =>
        {
            CurrentSnapshot = null;
            SubLowBandText = "-- dBFS";
            HeartBandText = "-- dBFS";
            LungBandText = "-- dBFS";
            PeakFrequencyText = "-- Hz";
            RmsDbFsText = "-- dBFS";
            PeakDbFsText = "-- dBFS";
        });
    }
}
