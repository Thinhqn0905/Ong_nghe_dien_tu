namespace StethoMonitor.Services.Audio;

public interface IAudioPlaybackService : IDisposable
{
    bool IsPlaying { get; }
    string? CurrentFilePath { get; }
    TimeSpan Position { get; }
    TimeSpan Duration { get; }

    event EventHandler<bool>? PlaybackStateChanged;

    Task PlayAsync(string wavFilePath, CancellationToken cancellationToken = default);
    Task StopAsync();
}
