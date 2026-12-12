namespace StethoMonitor.Core.Models;

/// <summary>
/// Sidecar metadata record exported alongside recorded WAV sessions.
/// </summary>
/// <param name="SessionId">Unique session identifier.</param>
/// <param name="StartedUtc">UTC timestamp when recording started.</param>
/// <param name="DurationSeconds">Recorded audio duration in seconds.</param>
/// <param name="SampleRateHz">Sampling rate in Hz.</param>
/// <param name="Sensor">Sensor identifier string.</param>
/// <param name="Mode">Auscultation mode string.</param>
/// <param name="Transport">Transport name (e.g., "BLE", "Serial", "Simulated").</param>
/// <param name="TotalSamples">Total PCM samples written to WAV.</param>
/// <param name="VbatMv">Last reported battery voltage in millivolts.</param>
/// <param name="EstimatedBpm">Estimated heart rate in BPM (0 if not available).</param>
/// <param name="Notes">Optional clinical or bench session notes.</param>
public sealed record RecordingMetadata(
    string SessionId,
    DateTimeOffset StartedUtc,
    double DurationSeconds,
    int SampleRateHz,
    string Sensor,
    string Mode,
    string Transport,
    int TotalSamples,
    int VbatMv,
    double EstimatedBpm,
    string Notes);
