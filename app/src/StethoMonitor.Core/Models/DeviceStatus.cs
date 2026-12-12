namespace StethoMonitor.Core.Models;

/// <summary>
/// Device telemetry and configuration status reported via BLE Status JSON or wire headers.
/// </summary>
/// <param name="Sensor">Active sensor identifier (e.g., "ICS43434", "PCM1808", "INMP441").</param>
/// <param name="Mode">Current auscultation filter mode.</param>
/// <param name="SampleRateHz">Sampling frequency in Hz.</param>
/// <param name="Encoding">Audio payload encoding (e.g., "pcm16", "dma_s24_i32le").</param>
/// <param name="VbatMv">Battery voltage in millivolts (0 if unavailable).</param>
/// <param name="VbatState">Battery state string (e.g., "NORMAL", "WARN", "STOP", "BYPASS").</param>
/// <param name="Sequence">Latest transmitted packet sequence number.</param>
/// <param name="Drops">Cumulative dropped packet count.</param>
/// <param name="ClipCount">Cumulative digital clipping hit count.</param>
/// <param name="Mtu">Negotiated BLE ATT MTU in bytes (0 for non-BLE transports).</param>
public sealed record DeviceStatus(
    string Sensor,
    AuscultationMode Mode,
    int SampleRateHz,
    string Encoding,
    int VbatMv,
    string VbatState,
    uint Sequence,
    uint Drops,
    uint ClipCount,
    int Mtu);
