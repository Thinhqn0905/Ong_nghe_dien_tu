using System.Globalization;
using System.Text;
using MailKit;
using MailKit.Net.Smtp;
using MailKit.Security;
using MimeKit;
using StethoMonitor.Config;
using StethoMonitor.Core.Audio;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Export;

/// <summary>
/// Exports StethoMonitor WAV recordings and JSON metadata sidecars via SMTP using MailKit/MimeKit.
/// </summary>
public sealed class EmailExporter
{
  private readonly SmtpSettings _settings;

  public EmailExporter(SmtpSettings settings)
  {
    _settings = settings ?? throw new ArgumentNullException(nameof(settings));
  }

  public async Task<string> ExportSessionAsync(
    ReadOnlyMemory<float> samples,
    RecordingMetadata metadata,
    CancellationToken cancellationToken = default)
  {
    ArgumentNullException.ThrowIfNull(metadata);
    if (samples.IsEmpty)
    {
      throw new InvalidOperationException("No audio samples available for email export.");
    }

    ValidateConfiguration();

    string stamp = DateTime.Now.ToString("yyyyMMdd_HHmmss", CultureInfo.InvariantCulture);
    string baseName = string.IsNullOrWhiteSpace(metadata.SessionId)
      ? $"stethomonitor_session_{stamp}"
      : metadata.SessionId;

    string tempDir = Path.Combine(Path.GetTempPath(), "StethoMonitorExport");
    Directory.CreateDirectory(tempDir);

    string wavPath = Path.Combine(tempDir, $"{baseName}.wav");
    string jsonPath = Path.Combine(tempDir, $"{baseName}.json");

    await Task.Run(
      () => WavFileWriter.WriteWavFile(wavPath, samples.Span, metadata.SampleRateHz),
      cancellationToken).ConfigureAwait(false);

    string json = SessionExporter.SerializeMetadataJson(metadata);
    await File.WriteAllTextAsync(jsonPath, json, new UTF8Encoding(false), cancellationToken).ConfigureAwait(false);

    try
    {
      await ExportRecordingFilesAsync(wavPath, jsonPath, metadata, cancellationToken).ConfigureAwait(false);
      return wavPath;
    }
    finally
    {
      TryDelete(wavPath);
      TryDelete(jsonPath);
    }
  }

  public async Task ExportRecordingFilesAsync(
    string wavPath,
    string? metadataJsonPath,
    RecordingMetadata? metadata = null,
    CancellationToken cancellationToken = default)
  {
    if (string.IsNullOrWhiteSpace(wavPath) || !File.Exists(wavPath))
    {
      throw new FileNotFoundException("WAV recording file not found for email export.", wavPath);
    }

    ValidateConfiguration();

    MimeMessage message = BuildMessage(wavPath, metadataJsonPath, metadata);

    using SmtpClient smtpClient = new();
    SecureSocketOptions socketOptions = _settings.UseSsl
      ? SecureSocketOptions.Auto
      : SecureSocketOptions.None;

    await smtpClient.ConnectAsync(_settings.Host, _settings.Port, socketOptions, cancellationToken).ConfigureAwait(false);
    await smtpClient.AuthenticateAsync(_settings.User, _settings.Password, cancellationToken).ConfigureAwait(false);
    await smtpClient.SendAsync(new SendRequest(message), cancellationToken).ConfigureAwait(false);
    await smtpClient.DisconnectAsync(true, cancellationToken).ConfigureAwait(false);
  }

  private MimeMessage BuildMessage(string wavPath, string? metadataJsonPath, RecordingMetadata? metadata)
  {
    MimeMessage message = new();
    message.From.Add(MailboxAddress.Parse(_settings.User));
    message.To.Add(MailboxAddress.Parse(_settings.RecipientEmail));

    string sessionLabel = metadata?.SessionId ?? Path.GetFileNameWithoutExtension(wavPath);
    message.Subject = $"[StethoMonitor] Auscultation Recording - {sessionLabel}";

    StringBuilder body = new();
    body.AppendLine("StethoMonitor electronic stethoscope recording attached (WAV + JSON metadata).");
    if (metadata is not null)
    {
      body.AppendLine();
      body.AppendLine($"Session ID   : {metadata.SessionId}");
      body.AppendLine($"Started (UTC): {metadata.StartedUtc:yyyy-MM-dd HH:mm:ss} UTC");
      body.AppendLine(string.Create(CultureInfo.InvariantCulture, $"Duration     : {metadata.DurationSeconds:F2} s ({metadata.TotalSamples} samples @ {metadata.SampleRateHz} Hz)"));
      body.AppendLine($"Sensor       : {metadata.Sensor}");
      body.AppendLine($"Mode         : {metadata.Mode}");
      body.AppendLine($"Transport    : {metadata.Transport}");
      body.AppendLine(string.Create(CultureInfo.InvariantCulture, $"Est. BPM     : {metadata.EstimatedBpm:F1}"));
      body.AppendLine($"Battery      : {metadata.VbatMv} mV");
      if (!string.IsNullOrWhiteSpace(metadata.Notes))
      {
        body.AppendLine($"Notes        : {metadata.Notes}");
      }
    }

    BodyBuilder bodyBuilder = new()
    {
      TextBody = body.ToString()
    };

    bodyBuilder.Attachments.Add(wavPath);
    if (!string.IsNullOrWhiteSpace(metadataJsonPath) && File.Exists(metadataJsonPath))
    {
      bodyBuilder.Attachments.Add(metadataJsonPath);
    }

    message.Body = bodyBuilder.ToMessageBody();
    return message;
  }

  private void ValidateConfiguration()
  {
    if (string.IsNullOrWhiteSpace(_settings.Host))
    {
      throw new InvalidOperationException("SMTP host is not configured.");
    }

    if (_settings.Port <= 0)
    {
      throw new InvalidOperationException("SMTP port is invalid.");
    }

    if (string.IsNullOrWhiteSpace(_settings.User) || string.IsNullOrWhiteSpace(_settings.Password))
    {
      throw new InvalidOperationException("SMTP credentials are missing.");
    }

    if (string.IsNullOrWhiteSpace(_settings.RecipientEmail))
    {
      throw new InvalidOperationException("Recipient email is not configured.");
    }
  }

  private static void TryDelete(string path)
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
}
