using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Contracts;

/// <summary>
/// Common transport abstraction for BLE GATT, USB Serial/UART wire, and simulated audio sources.
/// </summary>
public interface IStethoTransport : IAsyncDisposable
{
    /// <summary>Human-readable transport name.</summary>
    string Name { get; }

    /// <summary>Gets whether the transport is currently connected and streaming or ready.</summary>
    bool IsConnected { get; }

    /// <summary>Raised when a decoded normalized audio frame arrives.</summary>
    event EventHandler<AudioFrame>? FrameReceived;

    /// <summary>Raised when updated device telemetry/status arrives.</summary>
    event EventHandler<DeviceStatus>? StatusReceived;

    /// <summary>Raised whenever connection state transitions.</summary>
    event EventHandler<bool>? ConnectionStateChanged;

    /// <summary>Raised for diagnostic, protocol, or transport status messages.</summary>
    event EventHandler<string>? DiagnosticLog;

    /// <summary>
    /// Connects (if necessary) and starts audio streaming with the requested parameters.
    /// </summary>
    Task StartAsync(AuscultationMode mode, int sampleRateHz, SensorChannel sensor, CancellationToken ct = default);

    /// <summary>
    /// Stops streaming and releases active transport resources.
    /// </summary>
    Task StopAsync();

    /// <summary>
    /// Sends an auscultation filter mode update to the device.
    /// </summary>
    Task SendModeAsync(AuscultationMode mode, CancellationToken ct = default);

    /// <summary>
    /// Sends a digital/AFE gain command in dB (clamped to -12..+24 dB).
    /// </summary>
    Task SendGainAsync(sbyte gainDb, CancellationToken ct = default);
}
