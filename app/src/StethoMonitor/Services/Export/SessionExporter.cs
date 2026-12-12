using System.Globalization;
using System.Text;
using System.Text.Json;
using CommunityToolkit.Maui.Storage;
using Microsoft.Maui.Storage;
using StethoMonitor.Core.Audio;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Export;

public sealed record SavedRecordingInfo(
  string SessionId,
  string WavPath,
  string? MetadataPath,
  RecordingMetadata Metadata,
  long FileSizeBytes,
  DateTimeOffset CreatedUtc);

public sealed record SessionExportResult(
  string WavPath,
  string MetadataPath,
  string? CsvSummaryPath,
  RecordingMetadata Metadata);

public static class SessionExporter
{
  private static readonly JsonSerializerOptions JsonOptions = new()
  {
    WriteIndented = true,
    PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
    PropertyNameCaseInsensitive = true
  };

  public static string GetRecordingsDirectory()
  {
    string dir = Path.Combine(FileSystem.AppDataDirectory, "Recordings");
    Directory.CreateDirectory(dir);
    return dir;
  }

  public static string SerializeMetadataJson(RecordingMetadata metadata)
  {
    ArgumentNullException.ThrowIfNull(metadata);
    return JsonSerializer.Serialize(metadata, JsonOptions);
  }

  public static string GenerateCsvSummary(ReadOnlySpan<float> samples, RecordingMetadata metadata)
  {
    ArgumentNullException.ThrowIfNull(metadata);

    StringBuilder sb = new();
    sb.AppendLine($"# StethoMonitor Session Summary");
    sb.AppendLine($"# SessionId,{EscapeCsv(metadata.SessionId)}");
    sb.AppendLine($"# StartedUtc,{metadata.StartedUtc:O}");
    sb.AppendLine($"# DurationSeconds,{metadata.DurationSeconds.ToString("F3", CultureInfo.InvariantCulture)}");
    sb.AppendLine($"# SampleRateHz,{metadata.SampleRateHz}");
    sb.AppendLine($"# Sensor,{EscapeCsv(metadata.Sensor)}");
    sb.AppendLine($"# Mode,{EscapeCsv(metadata.Mode)}");
    sb.AppendLine($"# Transport,{EscapeCsv(metadata.Transport)}");
    sb.AppendLine($"# TotalSamples,{metadata.TotalSamples}");
    sb.AppendLine($"# VbatMv,{metadata.VbatMv}");
    sb.AppendLine($"# EstimatedBpm,{metadata.EstimatedBpm.ToString("F1", CultureInfo.InvariantCulture)}");
    sb.AppendLine($"# Notes,{EscapeCsv(metadata.Notes)}");
    sb.AppendLine("WindowIndex,StartSec,EndSec,Rms,RmsDbFs,Peak,PeakDbFs,ClipSamples");

    int fs = metadata.SampleRateHz > 0 ? metadata.SampleRateHz : 16000;
    int windowSamples = Math.Max(1, fs / 10); // 100 ms summary windows
    int windowIndex = 0;

    for (int offset = 0; offset < samples.Length; offset += windowSamples)
    {
      int len = Math.Min(windowSamples, samples.Length - offset);
      double sumSq = 0.0;
      float peak = 0f;
      int clips = 0;

      for (int i = 0; i < len; i++)
      {
        float v = samples[offset + i];
        float abs = MathF.Abs(v);
        sumSq += (double)v * v;
        if (abs > peak) peak = abs;
        if (abs >= 0.999f) clips++;
      }

      double rms = Math.Sqrt(sumSq / len);
      double rmsDb = 20.0 * Math.Log10(Math.Max(rms, 1e-9));
      double peakDb = 20.0 * Math.Log10(Math.Max(peak, 1e-9));
      double startSec = (double)offset / fs;
      double endSec = (double)(offset + len) / fs;

      sb.AppendLine(string.Create(
        CultureInfo.InvariantCulture,
        $"{windowIndex},{startSec:F3},{endSec:F3},{rms:F6},{rmsDb:F2},{peak:F6},{peakDb:F2},{clips}"));
      windowIndex++;
    }

    return sb.ToString();
  }

  public static async Task<SessionExportResult> SaveRecordingAsync(
    ReadOnlyMemory<float> samples,
    RecordingMetadata metadata,
    bool includeCsvSummary = false,
    CancellationToken ct = default)
  {
    ArgumentNullException.ThrowIfNull(metadata);
    if (samples.IsEmpty)
    {
      throw new InvalidOperationException("No audio samples available to save.");
    }

    string recordingsDir = GetRecordingsDirectory();
    string safeId = SanitizeFileName(
      string.IsNullOrWhiteSpace(metadata.SessionId)
        ? $"stetho_{DateTime.UtcNow:yyyyMMdd_HHmmss}"
        : metadata.SessionId);

    string wavPath = Path.Combine(recordingsDir, $"{safeId}.wav");
    string jsonPath = Path.Combine(recordingsDir, $"{safeId}.json");
    string? csvPath = includeCsvSummary ? Path.Combine(recordingsDir, $"{safeId}_summary.csv") : null;

    RecordingMetadata normalizedMetadata = metadata with
    {
      SessionId = safeId,
      TotalSamples = samples.Length,
      DurationSeconds = metadata.SampleRateHz > 0
        ? (double)samples.Length / metadata.SampleRateHz
        : metadata.DurationSeconds
    };

    await Task.Run(
      () => WavFileWriter.WriteWavFile(wavPath, samples.Span, normalizedMetadata.SampleRateHz),
      ct).ConfigureAwait(false);

    string json = SerializeMetadataJson(normalizedMetadata);
    await File.WriteAllTextAsync(jsonPath, json, new UTF8Encoding(false), ct).ConfigureAwait(false);

    if (csvPath is not null)
    {
      string csv = GenerateCsvSummary(samples.Span, normalizedMetadata);
      await File.WriteAllTextAsync(csvPath, csv, new UTF8Encoding(false), ct).ConfigureAwait(false);
    }

    return new SessionExportResult(wavPath, jsonPath, csvPath, normalizedMetadata);
  }

  public static async Task<FileSaverResult> SaveWavWithFileSaverAsync(
    IFileSaver fileSaver,
    ReadOnlyMemory<float> samples,
    RecordingMetadata metadata,
    CancellationToken ct = default)
  {
    ArgumentNullException.ThrowIfNull(fileSaver);
    ArgumentNullException.ThrowIfNull(metadata);
    if (samples.IsEmpty)
    {
      throw new InvalidOperationException("No audio samples available to export.");
    }

    byte[] wavBytes = await Task.Run(
      () => WavFileWriter.BuildWavBytes(samples.Span, metadata.SampleRateHz),
      ct).ConfigureAwait(false);

    string safeId = SanitizeFileName(
      string.IsNullOrWhiteSpace(metadata.SessionId)
        ? $"stetho_{DateTime.Now:yyyyMMdd_HHmmss}"
        : metadata.SessionId);

    using MemoryStream stream = new(wavBytes);
    FileSaverResult result = await fileSaver.SaveAsync($"{safeId}.wav", stream, ct).ConfigureAwait(false);

    // Write companion JSON sidecar next to the saved WAV when a local file path is available
    if (result.IsSuccessful && !string.IsNullOrWhiteSpace(result.FilePath))
    {
      try
      {
        string sidecarPath = Path.ChangeExtension(result.FilePath, ".json");
        string json = SerializeMetadataJson(metadata);
        await File.WriteAllTextAsync(sidecarPath, json, new UTF8Encoding(false), ct).ConfigureAwait(false);
      }
      catch
      {
      }
    }

    return result;
  }

  public static async Task<FileSaverResult> SaveCsvSummaryWithFileSaverAsync(
    IFileSaver fileSaver,
    ReadOnlyMemory<float> samples,
    RecordingMetadata metadata,
    CancellationToken ct = default)
  {
    ArgumentNullException.ThrowIfNull(fileSaver);
    ArgumentNullException.ThrowIfNull(metadata);
    if (samples.IsEmpty)
    {
      throw new InvalidOperationException("No audio samples available to export.");
    }

    string csv = GenerateCsvSummary(samples.Span, metadata);
    string safeId = SanitizeFileName(
      string.IsNullOrWhiteSpace(metadata.SessionId)
        ? $"stetho_{DateTime.Now:yyyyMMdd_HHmmss}"
        : metadata.SessionId);

    using MemoryStream stream = new(new UTF8Encoding(false).GetBytes(csv));
    return await fileSaver.SaveAsync($"{safeId}_summary.csv", stream, ct).ConfigureAwait(false);
  }

  public static IReadOnlyList<SavedRecordingInfo> ListSavedRecordings()
  {
    string recordingsDir = GetRecordingsDirectory();
    if (!Directory.Exists(recordingsDir))
    {
      return Array.Empty<SavedRecordingInfo>();
    }

    List<SavedRecordingInfo> items = new();
    foreach (string wavPath in Directory.EnumerateFiles(recordingsDir, "*.wav", SearchOption.TopDirectoryOnly))
    {
      try
      {
        FileInfo fileInfo = new(wavPath);
        string sessionId = Path.GetFileNameWithoutExtension(wavPath);
        string jsonPath = Path.ChangeExtension(wavPath, ".json");
        bool hasJson = File.Exists(jsonPath);

        RecordingMetadata? metadata = null;
        if (hasJson)
        {
          try
          {
            string json = File.ReadAllText(jsonPath, Encoding.UTF8);
            metadata = JsonSerializer.Deserialize<RecordingMetadata>(json, JsonOptions);
          }
          catch
          {
          }
        }

        if (metadata is null)
        {
          // Estimate duration from PCM16 mono WAV payload size (44-byte header)
          int estSamples = (int)Math.Max(0, (fileInfo.Length - 44) / 2);
          int estFs = 16000;
          metadata = new RecordingMetadata(
            SessionId: sessionId,
            StartedUtc: new DateTimeOffset(fileInfo.CreationTimeUtc, TimeSpan.Zero),
            DurationSeconds: (double)estSamples / estFs,
            SampleRateHz: estFs,
            Sensor: "Unknown",
            Mode: "Raw",
            Transport: "Unknown",
            TotalSamples: estSamples,
            VbatMv: 0,
            EstimatedBpm: 0,
            Notes: string.Empty);
        }

        items.Add(new SavedRecordingInfo(
          SessionId: metadata.SessionId,
          WavPath: wavPath,
          MetadataPath: hasJson ? jsonPath : null,
          Metadata: metadata,
          FileSizeBytes: fileInfo.Length,
          CreatedUtc: metadata.StartedUtc != default
            ? metadata.StartedUtc
            : new DateTimeOffset(fileInfo.LastWriteTimeUtc, TimeSpan.Zero)));
      }
      catch
      {
      }
    }

    items.Sort((a, b) => b.CreatedUtc.CompareTo(a.CreatedUtc));
    return items;
  }

  public static void DeleteRecording(string wavPath)
  {
    if (string.IsNullOrWhiteSpace(wavPath))
    {
      return;
    }

    TryDeleteFile(wavPath);
    TryDeleteFile(Path.ChangeExtension(wavPath, ".json"));
    string summaryCsv = Path.Combine(
      Path.GetDirectoryName(wavPath) ?? string.Empty,
      $"{Path.GetFileNameWithoutExtension(wavPath)}_summary.csv");
    TryDeleteFile(summaryCsv);
  }

  private static void TryDeleteFile(string path)
  {
    try
    {
      if (File.Exists(path))
      {
        File.Delete(path);
      }
    }
    catch
    {
    }
  }

  private static string SanitizeFileName(string name)
  {
    char[] invalid = Path.GetInvalidFileNameChars();
    StringBuilder sb = new(name.Length);
    foreach (char c in name.Trim())
    {
      sb.Append(Array.IndexOf(invalid, c) >= 0 ? '_' : c);
    }

    return sb.Length > 0 ? sb.ToString() : $"stetho_{DateTime.UtcNow:yyyyMMdd_HHmmss}";
  }

  private static string EscapeCsv(string? value)
  {
    if (string.IsNullOrEmpty(value))
    {
      return string.Empty;
    }

    if (value.Contains(',') || value.Contains('"') || value.Contains('\n') || value.Contains('\r'))
    {
      return $"\"{value.Replace("\"", "\"\"")}\"";
    }

    return value;
  }
}
