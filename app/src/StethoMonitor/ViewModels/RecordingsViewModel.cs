using System.Collections.ObjectModel;
using CommunityToolkit.Maui.Storage;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StethoMonitor.Core.Audio;
using StethoMonitor.Core.Models;
using StethoMonitor.Services.Audio;
using StethoMonitor.Services.Export;

namespace StethoMonitor.ViewModels;

public sealed class RecordingListItem
{
    public RecordingListItem(SavedRecordingInfo info)
    {
        Info = info;
    }

    public SavedRecordingInfo Info { get; }
    public string SessionId => Info.SessionId;
    public string ModeBadge => Info.Metadata.Mode.ToUpperInvariant();
    public string SensorBadge => Info.Metadata.Sensor;
    public string TransportBadge => Info.Metadata.Transport;
    public string DurationText => $"{Info.Metadata.DurationSeconds:F1} s";
    public string FileSizeText => $"{Info.FileSizeBytes / 1024.0:F1} KB";
    public string BpmText => Info.Metadata.EstimatedBpm > 0 ? $"{Info.Metadata.EstimatedBpm:F0} BPM" : "-- BPM";
    public string SampleRateText => $"{Info.Metadata.SampleRateHz} Hz";
    public string TimestampText => Info.CreatedUtc.ToLocalTime().ToString("dd/MM/yyyy HH:mm:ss");
    public string BatteryText => Info.Metadata.VbatMv > 0 ? $"{Info.Metadata.VbatMv / 1000.0:F2} V" : "-- V";
    public string NotesText => string.IsNullOrWhiteSpace(Info.Metadata.Notes) ? "(Không có ghi chú)" : Info.Metadata.Notes;
    public string HasMetadataText => Info.MetadataPath is not null ? "WAV + JSON" : "Chỉ WAV";
}

public partial class RecordingsViewModel : ObservableObject
{
    private readonly IFileSaver _fileSaver;
    private readonly EmailExporter _emailExporter;
    private readonly IAudioPlaybackService _playbackService;
    private IDispatcherTimer? _playbackTimer;

    public RecordingsViewModel(
        IFileSaver fileSaver,
        EmailExporter emailExporter,
        IAudioPlaybackService playbackService)
    {
        _fileSaver = fileSaver;
        _emailExporter = emailExporter;
        _playbackService = playbackService;
        _playbackService.PlaybackStateChanged += OnPlaybackStateChanged;
        Refresh();
    }

    public ObservableCollection<RecordingListItem> Recordings { get; } = new();

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(HasSelection))]
    [NotifyPropertyChangedFor(nameof(SelectedMetadataJson))]
    [NotifyPropertyChangedFor(nameof(SelectedModeName))]
    private RecordingListItem? _selectedRecording;

    [ObservableProperty]
    private float[]? _previewSamples;

    [ObservableProperty]
    private double _playbackProgress;

    [ObservableProperty]
    private string _playbackTimeText = "00:00 / 00:00";

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(PlayButtonText))]
    private bool _isPlaying;

    [ObservableProperty]
    private bool _isEmpty = true;

    [ObservableProperty]
    private bool _isBusy;

    [ObservableProperty]
    private string _statusMessage = string.Empty;

    public bool HasSelection => SelectedRecording is not null;

    public string SelectedModeName => SelectedRecording?.Info.Metadata.Mode ?? "Heart";

    public string PlayButtonText => IsPlaying ? "Dừng phát" : "Nghe lại WAV";

    public string SelectedMetadataJson => SelectedRecording is not null
        ? SessionExporter.SerializeMetadataJson(SelectedRecording.Info.Metadata)
        : string.Empty;

    partial void OnSelectedRecordingChanged(RecordingListItem? value)
    {
        _ = StopPlaybackAsync();
        LoadPreview(value);
    }

    private void LoadPreview(RecordingListItem? item)
    {
        PlaybackProgress = 0.0;

        if (item is null || !File.Exists(item.Info.WavPath))
        {
            PreviewSamples = null;
            PlaybackTimeText = "00:00 / 00:00";
            return;
        }

        try
        {
            (float[] samples, int fs) = WavFileWriter.ReadWavFile(item.Info.WavPath);
            PreviewSamples = samples;
            TimeSpan total = fs > 0 ? TimeSpan.FromSeconds((double)samples.Length / fs) : TimeSpan.Zero;
            PlaybackTimeText = $"00:00 / {total:mm\\:ss}";
        }
        catch (Exception ex)
        {
            PreviewSamples = null;
            PlaybackTimeText = "00:00 / 00:00";
            StatusMessage = $"Không thể đọc xem trước WAV: {ex.Message}";
        }
    }

    private void OnPlaybackStateChanged(object? sender, bool playing)
    {
        MainThread.BeginInvokeOnMainThread(() =>
        {
            IsPlaying = playing;
            if (playing)
            {
                EnsurePlaybackTimerStarted();
            }
            else
            {
                _playbackTimer?.Stop();
                PlaybackProgress = 0.0;
                if (SelectedRecording is not null)
                {
                    TimeSpan dur = TimeSpan.FromSeconds(Math.Max(0, SelectedRecording.Info.Metadata.DurationSeconds));
                    PlaybackTimeText = $"00:00 / {dur:mm\\:ss}";
                }
            }
        });
    }

    private void EnsurePlaybackTimerStarted()
    {
        if (_playbackTimer is null && Application.Current?.Dispatcher is not null)
        {
            _playbackTimer = Application.Current.Dispatcher.CreateTimer();
            _playbackTimer.Interval = TimeSpan.FromMilliseconds(50);
            _playbackTimer.IsRepeating = true;
            _playbackTimer.Tick += (_, _) =>
            {
                if (!_playbackService.IsPlaying)
                {
                    return;
                }

                TimeSpan pos = _playbackService.Position;
                TimeSpan dur = _playbackService.Duration;
                PlaybackProgress = dur.TotalSeconds > 0 ? Math.Clamp(pos.TotalSeconds / dur.TotalSeconds, 0.0, 1.0) : 0.0;
                PlaybackTimeText = $"{pos:mm\\:ss} / {dur:mm\\:ss}";
            };
        }

        if (_playbackTimer is not null && !_playbackTimer.IsRunning)
        {
            _playbackTimer.Start();
        }
    }

    [RelayCommand]
    private async Task TogglePlayAsync(RecordingListItem? item)
    {
        RecordingListItem? target = item ?? SelectedRecording;
        if (target is null)
        {
            return;
        }

        if (IsPlaying)
        {
            await StopPlaybackAsync();
            StatusMessage = "Đã dừng phát bản ghi.";
            return;
        }

        try
        {
            await _playbackService.PlayAsync(target.Info.WavPath);
            StatusMessage = $"Đang phát lại: {target.SessionId}.wav";
        }
        catch (Exception ex)
        {
            StatusMessage = $"Lỗi phát lại WAV: {ex.Message}";
        }
    }

    private async Task StopPlaybackAsync()
    {
        try
        {
            await _playbackService.StopAsync();
        }
        catch
        {
        }
    }

    [RelayCommand]
    public void Refresh()
    {
        IReadOnlyList<SavedRecordingInfo> list = SessionExporter.ListSavedRecordings();
        string? prevId = SelectedRecording?.SessionId;

        Recordings.Clear();
        foreach (SavedRecordingInfo item in list)
        {
            Recordings.Add(new RecordingListItem(item));
        }

        IsEmpty = Recordings.Count == 0;
        SelectedRecording = prevId is not null
            ? Recordings.FirstOrDefault(r => r.SessionId == prevId) ?? Recordings.FirstOrDefault()
            : Recordings.FirstOrDefault();

        StatusMessage = IsEmpty
            ? "Chưa có bản ghi nào. Bấm REC ở tab Nghe trực tiếp để lưu WAV + JSON."
            : $"Tìm thấy {Recordings.Count} bản ghi WAV trong thư mục ứng dụng.";
    }

    [RelayCommand]
    private void SelectRecording(RecordingListItem? item)
    {
        SelectedRecording = item;
    }

    [RelayCommand]
    private async Task ExportRecordingAsync(RecordingListItem? item)
    {
        RecordingListItem? target = item ?? SelectedRecording;
        if (target is null || IsBusy)
        {
            return;
        }

        IsBusy = true;
        try
        {
            if (!File.Exists(target.Info.WavPath))
            {
                StatusMessage = "Không tìm thấy tệp WAV trên đĩa.";
                return;
            }

            await using FileStream wavStream = File.OpenRead(target.Info.WavPath);
            string fileName = Path.GetFileName(target.Info.WavPath);
            FileSaverResult result = await _fileSaver.SaveAsync(fileName, wavStream, CancellationToken.None);

            if (result.IsSuccessful && !string.IsNullOrWhiteSpace(result.FilePath) && target.Info.MetadataPath is not null && File.Exists(target.Info.MetadataPath))
            {
                try
                {
                    string sidecarDest = Path.ChangeExtension(result.FilePath, ".json");
                    File.Copy(target.Info.MetadataPath, sidecarDest, overwrite: true);
                }
                catch
                {
                }
            }

            StatusMessage = result.IsSuccessful
                ? $"Đã xuất bản ghi tới: {result.FilePath}"
                : $"Hủy hoặc lỗi xuất tệp: {result.Exception?.Message ?? "Đã hủy"}";
        }
        catch (Exception ex)
        {
            StatusMessage = $"Lỗi xuất bản ghi: {ex.Message}";
        }
        finally
        {
            IsBusy = false;
        }
    }

    [RelayCommand]
    private async Task EmailRecordingAsync(RecordingListItem? item)
    {
        RecordingListItem? target = item ?? SelectedRecording;
        if (target is null || IsBusy)
        {
            return;
        }

        IsBusy = true;
        try
        {
            await _emailExporter.ExportRecordingFilesAsync(
                target.Info.WavPath,
                target.Info.MetadataPath,
                target.Info.Metadata);

            StatusMessage = $"Đã gửi email đính kèm {target.SessionId}.wav + .json thành công.";
        }
        catch (Exception ex)
        {
            StatusMessage = $"Lỗi gửi email: {ex.Message}";
        }
        finally
        {
            IsBusy = false;
        }
    }

    [RelayCommand]
    private async Task DeleteRecordingAsync(RecordingListItem? item)
    {
        RecordingListItem? target = item ?? SelectedRecording;
        if (target is null)
        {
            return;
        }

        await StopPlaybackAsync();
        SessionExporter.DeleteRecording(target.Info.WavPath);
        StatusMessage = $"Đã xóa bản ghi {target.SessionId}.";
        Refresh();
    }
}
