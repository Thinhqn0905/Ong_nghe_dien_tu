using StethoMonitor.Config;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Transport;

/// <summary>
/// Factory and lifecycle manager for StethoMonitor transports (Simulated, BLE, Serial).
/// Forwards transport events so ViewModels can subscribe once across transport switches.
/// </summary>
public sealed class StethoConnectionManager : IAsyncDisposable
{
  private DeviceSettings _settings;
  private IStethoTransport? _activeTransport;

  public StethoConnectionManager() : this(new DeviceSettings())
  {
  }

  public StethoConnectionManager(DeviceSettings settings)
  {
    _settings = settings ?? new DeviceSettings();
  }

  public IStethoTransport? ActiveTransport => _activeTransport;
  public ConnectionTransportType CurrentTransportType { get; private set; } = ConnectionTransportType.Simulated;
  public bool IsConnected => _activeTransport?.IsConnected ?? false;

  public event EventHandler<AudioFrame>? FrameReceived;
  public event EventHandler<DeviceStatus>? StatusReceived;
  public event EventHandler<bool>? ConnectionStateChanged;
  public event EventHandler<string>? DiagnosticLog;

  public void UpdateSettings(DeviceSettings settings)
  {
    _settings = settings ?? throw new ArgumentNullException(nameof(settings));
  }

  public IStethoTransport CreateTransport(ConnectionTransportType transportType, DeviceSettings? overrideSettings = null)
  {
    DeviceSettings cfg = overrideSettings ?? _settings;

    return transportType switch
    {
      ConnectionTransportType.Simulated => new SimulatedStethoTransport(),
      ConnectionTransportType.Ble => new BleStethoTransport(cfg.BleDeviceName),
      ConnectionTransportType.Serial => CreateSerialTransport(cfg),
      _ => new SimulatedStethoTransport()
    };
  }

  public Task<IStethoTransport> ConnectAsync(
    AuscultationMode mode,
    int sampleRateHz,
    SensorChannel sensor,
    CancellationToken ct = default)
  {
    return ConnectAsync(_settings.GetTransportTypeEnum(), mode, sampleRateHz, sensor, ct);
  }

  public async Task<IStethoTransport> ConnectAsync(
    ConnectionTransportType transportType,
    AuscultationMode mode,
    int sampleRateHz,
    SensorChannel sensor,
    CancellationToken ct = default)
  {
    await DisconnectAsync().ConfigureAwait(false);

    IStethoTransport transport = CreateTransport(transportType);
    AttachEvents(transport);
    _activeTransport = transport;
    CurrentTransportType = transportType;

    try
    {
      await transport.StartAsync(mode, sampleRateHz, sensor, ct).ConfigureAwait(false);
      return transport;
    }
    catch
    {
      await DisconnectAsync().ConfigureAwait(false);
      throw;
    }
  }

  public async Task DisconnectAsync()
  {
    IStethoTransport? transport = Interlocked.Exchange(ref _activeTransport, null);
    if (transport is null)
    {
      return;
    }

    try
    {
      await transport.StopAsync().ConfigureAwait(false);
    }
    catch
    {
    }
    finally
    {
      DetachEvents(transport);
    }

    try
    {
      await transport.DisposeAsync().ConfigureAwait(false);
    }
    catch
    {
    }
  }

  public Task SendModeAsync(AuscultationMode mode, CancellationToken ct = default)
  {
    IStethoTransport? transport = _activeTransport;
    return transport is not null
      ? transport.SendModeAsync(mode, ct)
      : Task.CompletedTask;
  }

  public Task SendGainAsync(sbyte gainDb, CancellationToken ct = default)
  {
    IStethoTransport? transport = _activeTransport;
    return transport is not null
      ? transport.SendGainAsync(gainDb, ct)
      : Task.CompletedTask;
  }

  public async ValueTask DisposeAsync()
  {
    await DisconnectAsync().ConfigureAwait(false);
  }

  private IStethoTransport CreateSerialTransport(DeviceSettings cfg)
  {
#if WINDOWS
    return new SerialStethoTransport(cfg.SerialPort, cfg.SerialBaud);
#else
    DiagnosticLog?.Invoke(this, "[Transport] USB Serial / UART transport is only supported on Windows desktop.");
    throw new PlatformNotSupportedException("USB Serial / UART transport is only available on Windows.");
#endif
  }

  private void AttachEvents(IStethoTransport transport)
  {
    transport.FrameReceived += OnTransportFrameReceived;
    transport.StatusReceived += OnTransportStatusReceived;
    transport.ConnectionStateChanged += OnTransportConnectionStateChanged;
    transport.DiagnosticLog += OnTransportDiagnosticLog;
  }

  private void DetachEvents(IStethoTransport transport)
  {
    transport.FrameReceived -= OnTransportFrameReceived;
    transport.StatusReceived -= OnTransportStatusReceived;
    transport.ConnectionStateChanged -= OnTransportConnectionStateChanged;
    transport.DiagnosticLog -= OnTransportDiagnosticLog;
  }

  private void OnTransportFrameReceived(object? sender, AudioFrame frame) =>
    FrameReceived?.Invoke(this, frame);

  private void OnTransportStatusReceived(object? sender, DeviceStatus status) =>
    StatusReceived?.Invoke(this, status);

  private void OnTransportConnectionStateChanged(object? sender, bool isConnected) =>
    ConnectionStateChanged?.Invoke(this, isConnected);

  private void OnTransportDiagnosticLog(object? sender, string message) =>
    DiagnosticLog?.Invoke(this, message);
}
