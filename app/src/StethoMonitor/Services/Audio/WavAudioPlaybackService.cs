using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using StethoMonitor.Core.Audio;

namespace StethoMonitor.Services.Audio;

/// <summary>
/// Cross-platform native PCM16 WAV playback service with zero third-party native dependencies.
/// Uses WinMM MCI on Windows, MediaPlayer on Android, and AVAudioPlayer on iOS.
/// </summary>
public sealed class WavAudioPlaybackService : IAudioPlaybackService
{
    private readonly object _sync = new();
    private readonly Stopwatch _clock = new();
    private bool _isPlaying;
    private string? _currentFilePath;
    private TimeSpan _duration = TimeSpan.Zero;
    private CancellationTokenSource? _monitorCts;

#if WINDOWS
    private const string MciAlias = "StethoMonitorWav";

    [DllImport("winmm.dll", CharSet = CharSet.Unicode)]
    private static extern int mciSendString(string command, StringBuilder? buffer, int bufferSize, IntPtr hwndCallback);
#elif ANDROID
    private Android.Media.MediaPlayer? _androidPlayer;
#elif IOS
    private AVFoundation.AVAudioPlayer? _iosPlayer;
#endif

    public bool IsPlaying
    {
        get
        {
            lock (_sync)
            {
                return _isPlaying;
            }
        }
    }

    public string? CurrentFilePath
    {
        get
        {
            lock (_sync)
            {
                return _currentFilePath;
            }
        }
    }

    public TimeSpan Duration
    {
        get
        {
            lock (_sync)
            {
                return _duration;
            }
        }
    }

    public TimeSpan Position
    {
        get
        {
            lock (_sync)
            {
                if (!_isPlaying)
                {
                    return TimeSpan.Zero;
                }

                TimeSpan elapsed = _clock.Elapsed;
                return _duration > TimeSpan.Zero && elapsed > _duration ? _duration : elapsed;
            }
        }
    }

    public event EventHandler<bool>? PlaybackStateChanged;

    public async Task PlayAsync(string wavFilePath, CancellationToken cancellationToken = default)
    {
        if (string.IsNullOrWhiteSpace(wavFilePath) || !File.Exists(wavFilePath))
        {
            throw new FileNotFoundException("Không tìm thấy tệp WAV để phát lại.", wavFilePath);
        }

        await StopAsync().ConfigureAwait(false);

        (float[] samples, int sampleRateHz) = WavFileWriter.ReadWavFile(wavFilePath);
        TimeSpan duration = sampleRateHz > 0
            ? TimeSpan.FromSeconds((double)samples.Length / sampleRateHz)
            : TimeSpan.Zero;

        lock (_sync)
        {
            _currentFilePath = wavFilePath;
            _duration = duration;
        }

#if WINDOWS
        string escapedPath = wavFilePath.Replace("\"", string.Empty);
        int openErr = mciSendString($"open \"{escapedPath}\" type waveaudio alias {MciAlias}", null, 0, IntPtr.Zero);
        if (openErr != 0)
        {
            throw new InvalidOperationException($"Không thể mở thiết bị âm thanh Windows (MCI lỗi {openErr}).");
        }

        int playErr = mciSendString($"play {MciAlias} from 0", null, 0, IntPtr.Zero);
        if (playErr != 0)
        {
            mciSendString($"close {MciAlias}", null, 0, IntPtr.Zero);
            throw new InvalidOperationException($"Không thể phát WAV trên Windows (MCI lỗi {playErr}).");
        }
#elif ANDROID
        var player = new Android.Media.MediaPlayer();
        player.SetDataSource(wavFilePath);
        player.Prepare();
        player.Start();
        lock (_sync)
        {
            _androidPlayer = player;
        }
#elif IOS
        var session = AVFoundation.AVAudioSession.SharedInstance();
        session.SetCategory(AVFoundation.AVAudioSessionCategory.Playback, out _);
        session.SetActive(true, out _);
        using var url = Foundation.NSUrl.FromFilename(wavFilePath);
        var player = AVFoundation.AVAudioPlayer.FromUrl(url);
        player?.PrepareToPlay();
        player?.Play();
        lock (_sync)
        {
            _iosPlayer = player;
        }
#endif

        CancellationTokenSource cts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        lock (_sync)
        {
            _monitorCts = cts;
            _isPlaying = true;
            _clock.Restart();
        }

        PlaybackStateChanged?.Invoke(this, true);

        if (duration > TimeSpan.Zero)
        {
            _ = MonitorCompletionAsync(duration, cts.Token);
        }
    }

    public Task StopAsync()
    {
        bool wasPlaying;
        CancellationTokenSource? cts;

        lock (_sync)
        {
            wasPlaying = _isPlaying;
            _isPlaying = false;
            _clock.Reset();
            cts = _monitorCts;
            _monitorCts = null;
        }

        try
        {
            cts?.Cancel();
            cts?.Dispose();
        }
        catch
        {
        }

#if WINDOWS
        mciSendString($"stop {MciAlias}", null, 0, IntPtr.Zero);
        mciSendString($"close {MciAlias}", null, 0, IntPtr.Zero);
#elif ANDROID
        lock (_sync)
        {
            if (_androidPlayer is not null)
            {
                try { _androidPlayer.Stop(); } catch { }
                try { _androidPlayer.Release(); } catch { }
                _androidPlayer.Dispose();
                _androidPlayer = null;
            }
        }
#elif IOS
        lock (_sync)
        {
            if (_iosPlayer is not null)
            {
                try { _iosPlayer.Stop(); } catch { }
                _iosPlayer.Dispose();
                _iosPlayer = null;
            }
        }
#endif

        if (wasPlaying)
        {
            PlaybackStateChanged?.Invoke(this, false);
        }

        return Task.CompletedTask;
    }

    private async Task MonitorCompletionAsync(TimeSpan duration, CancellationToken ct)
    {
        try
        {
            await Task.Delay(duration + TimeSpan.FromMilliseconds(150), ct).ConfigureAwait(false);
            if (!ct.IsCancellationRequested)
            {
                await StopAsync().ConfigureAwait(false);
            }
        }
        catch (OperationCanceledException)
        {
        }
    }

    public void Dispose()
    {
        StopAsync().GetAwaiter().GetResult();
    }
}
