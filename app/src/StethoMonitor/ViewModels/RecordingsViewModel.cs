using System.Collections.ObjectModel;
using CommunityToolkit.Maui.Storage;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StethoMonitor.Core.Models;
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

    public RecordingsViewModel(IFileSaver fileSaver, EmailExporter emailExporter)
    {
        _fileSaver = fileSaver;
        _emailExporter = emailExporter;
        Refresh();
    }

    public ObservableCollection<RecordingListItem> Recordings { get; } = new();

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(HasSelection))]
    [NotifyPropertyChangedFor(nameof(SelectedMetadataJson))]
    private RecordingListItem? _selectedRecording;

    [ObservableProperty]
    private bool _isEmpty = true;

    [ObservableProperty]
    private bool _isBusy;

    [ObservableProperty]
    private string _statusMessage = string.Empty;

    public bool HasSelection => SelectedRecording is not null;

    public string SelectedMetadataJson => SelectedRecording is not null
        ? SessionExporter.SerializeMetadataJson(SelectedRecording.Info.Metadata)
        : string.Empty;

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
    private void DeleteRecording(RecordingListItem? item)
    {
        RecordingListItem? target = item ?? SelectedRecording;
        if (target is null)
        {
            return;
        }

        SessionExporter.DeleteRecording(target.Info.WavPath);
        StatusMessage = $"Đã xóa bản ghi {target.SessionId}.";
        Refresh();
    }
}
