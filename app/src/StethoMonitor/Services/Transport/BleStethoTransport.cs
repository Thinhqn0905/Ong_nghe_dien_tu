using System.Text;
using Plugin.BLE;
using Plugin.BLE.Abstractions;
using Plugin.BLE.Abstractions.Contracts;
using Plugin.BLE.Abstractions.EventArgs;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Transport;

/// <summary>
/// BLE GATT transport for the ESP32-S3 StethoMonitor NimBLE peripheral
/// (Service 57E70001, Control 57E70002, Audio 57E70003, Status 57E70004).
/// </summary>
public sealed class BleStethoTransport : IStethoTransport
{
  private const int RequestedMtu = 247;
  private const int DefaultScanTimeoutMs = 10000;

  private readonly IBluetoothLE _bluetooth;
  private readonly IAdapter _adapter;
  private readonly string _deviceName;
  private readonly SemaphoreSlim _lifecycleLock = new(1, 1);

  private IDevice? _device;
  private ICharacteristic? _controlChar;
  private ICharacteristic? _audioChar;
  private ICharacteristic? _statusChar;

  private volatile bool _isConnected;
  private int _activeSampleRateHz = 16000;
  private SensorChannel _activeChannel = SensorChannel.Ics43434Digital;
  private long _packetCount;
  private DateTime _lastDiagLogUtc = DateTime.MinValue;

  public BleStethoTransport(string? deviceName = null)
  {
    _deviceName = string.IsNullOrWhiteSpace(deviceName)
      ? BleStethoContract.DefaultDeviceName
      : deviceName.Trim();
    _bluetooth = CrossBluetoothLE.Current;
    _adapter = _bluetooth.Adapter;
  }

  public string Name => $"BLE ({_deviceName})";
  public bool IsConnected => _isConnected;

  public event EventHandler<AudioFrame>? FrameReceived;
  public event EventHandler<DeviceStatus>? StatusReceived;
  public event EventHandler<bool>? ConnectionStateChanged;
  public event EventHandler<string>? DiagnosticLog;

  public async Task StartAsync(
    AuscultationMode mode,
    int sampleRateHz,
    SensorChannel sensor,
    CancellationToken ct = default)
  {
    await _lifecycleLock.WaitAsync(ct).ConfigureAwait(false);
    try
    {
      if (_isConnected)
      {
        return;
      }

      if (_bluetooth.State != BluetoothState.On)
      {
        throw new InvalidOperationException("Bluetooth is not enabled.");
      }

      _activeSampleRateHz = sampleRateHz == 8000 ? 8000 : 16000;
      _activeChannel = sensor;
      _packetCount = 0;
      _lastDiagLogUtc = DateTime.MinValue;

      IDevice device = await ScanAndConnectAsync(ct).ConfigureAwait(false);
      _device = device;
      _adapter.DeviceDisconnected += OnAdapterDeviceDisconnected;
      _adapter.DeviceConnectionLost += OnAdapterDeviceConnectionLost;

      try
      {
        DiagnosticLog?.Invoke(this, $"[BLE] Requesting ATT MTU {RequestedMtu}...");
        int negotiatedMtu = await device.RequestMtuAsync(RequestedMtu).ConfigureAwait(false);
        DiagnosticLog?.Invoke(this, $"[BLE] Negotiated MTU = {negotiatedMtu}");
      }
      catch (Exception ex)
      {
        DiagnosticLog?.Invoke(this, $"[BLE] MTU negotiation note: {ex.Message}");
      }

      DiagnosticLog?.Invoke(this, $"[BLE] Discovering service {BleStethoContract.ServiceUuid}...");
      IService? service = await device.GetServiceAsync(BleStethoContract.ServiceUuid, ct).ConfigureAwait(false);
      if (service is null)
      {
        throw new InvalidOperationException(
          $"StethoMonitor GATT service ({BleStethoContract.ServiceUuid}) not found on '{device.Name}'.");
      }

      _controlChar = await service.GetCharacteristicAsync(BleStethoContract.ControlCharUuid).ConfigureAwait(false);
      _audioChar = await service.GetCharacteristicAsync(BleStethoContract.AudioCharUuid).ConfigureAwait(false);
      _statusChar = await service.GetCharacteristicAsync(BleStethoContract.StatusCharUuid).ConfigureAwait(false);

      if (_audioChar is null)
      {
        throw new InvalidOperationException("Audio notification characteristic (57E70003) not found.");
      }

      _audioChar.ValueUpdated += OnAudioValueUpdated;
      await _audioChar.StartUpdatesAsync(ct).ConfigureAwait(false);
      DiagnosticLog?.Invoke(this, "[BLE] Subscribed to Audio characteristic (57E70003).");

      if (_statusChar is not null)
      {
        _statusChar.ValueUpdated += OnStatusValueUpdated;
        if (_statusChar.CanUpdate)
        {
          await _statusChar.StartUpdatesAsync(ct).ConfigureAwait(false);
          DiagnosticLog?.Invoke(this, "[BLE] Subscribed to Status characteristic (57E70004).");
        }

        if (_statusChar.CanRead)
        {
          try
          {
            var (initialBytes, _) = await _statusChar.ReadAsync(ct).ConfigureAwait(false);
            TryHandleStatusBytes(initialBytes);
          }
          catch (Exception ex)
          {
            DiagnosticLog?.Invoke(this, $"[BLE] Initial status read note: {ex.Message}");
          }
        }
      }

      if (_controlChar is not null && _controlChar.CanWrite)
      {
        byte[] startCmd = BleStethoContract.BuildStartCommand(mode, _activeSampleRateHz, sensor);
        await _controlChar.WriteAsync(startCmd, ct).ConfigureAwait(false);
        DiagnosticLog?.Invoke(this, $"[BLE] Sent START (mode={mode}, fs={_activeSampleRateHz}, sensor={sensor}).");

        try
        {
          byte[] statusReq = BleStethoContract.BuildStatusRequestCommand();
          await _controlChar.WriteAsync(statusReq, ct).ConfigureAwait(false);
        }
        catch (Exception ex)
        {
          DiagnosticLog?.Invoke(this, $"[BLE] REQ_STATUS note: {ex.Message}");
        }
      }

      _isConnected = true;
      ConnectionStateChanged?.Invoke(this, true);
    }
    catch (Exception ex)
    {
      DiagnosticLog?.Invoke(this, $"[BLE ERR] Connect failed: {ex.Message}");
      await CleanupInternalAsync(sendStopCommand: false).ConfigureAwait(false);
      throw;
    }
    finally
    {
      _lifecycleLock.Release();
    }
  }

  public async Task StopAsync()
  {
    await _lifecycleLock.WaitAsync().ConfigureAwait(false);
    try
    {
      await CleanupInternalAsync(sendStopCommand: true).ConfigureAwait(false);
    }
    finally
    {
      _lifecycleLock.Release();
    }
  }

  public async Task SendModeAsync(AuscultationMode mode, CancellationToken ct = default)
  {
    ICharacteristic? control = _controlChar;
    if (!_isConnected || control is null || !control.CanWrite)
    {
      return;
    }

    byte[] cmd = BleStethoContract.BuildSetModeCommand(mode);
    await control.WriteAsync(cmd, ct).ConfigureAwait(false);
    DiagnosticLog?.Invoke(this, $"[BLE] Sent SET_MODE ({mode}).");
  }

  public async Task SendGainAsync(sbyte gainDb, CancellationToken ct = default)
  {
    ICharacteristic? control = _controlChar;
    if (!_isConnected || control is null || !control.CanWrite)
    {
      return;
    }

    sbyte clamped = (sbyte)Math.Clamp((int)gainDb, -12, 24);
    byte[] cmd = BleStethoContract.BuildSetGainCommand(clamped);
    await control.WriteAsync(cmd, ct).ConfigureAwait(false);
    DiagnosticLog?.Invoke(this, $"[BLE] Sent SET_GAIN ({clamped} dB).");
  }

  public async Task RequestStatusAsync(CancellationToken ct = default)
  {
    ICharacteristic? control = _controlChar;
    if (!_isConnected || control is null || !control.CanWrite)
    {
      return;
    }

    byte[] cmd = BleStethoContract.BuildStatusRequestCommand();
    await control.WriteAsync(cmd, ct).ConfigureAwait(false);
  }

  public async ValueTask DisposeAsync()
  {
    await StopAsync().ConfigureAwait(false);
    _lifecycleLock.Dispose();
  }

  private async Task<IDevice> ScanAndConnectAsync(CancellationToken ct)
  {
    TaskCompletionSource<IDevice> discovered = new(TaskCreationOptions.RunContinuationsAsynchronously);

    void OnDeviceDiscovered(object? sender, DeviceEventArgs args)
    {
      IDevice? candidate = args.Device;
      if (candidate is null)
      {
        return;
      }

      string name = candidate.Name ?? string.Empty;
      bool nameMatches =
        name.Equals(_deviceName, StringComparison.OrdinalIgnoreCase)
        || name.Contains(_deviceName, StringComparison.OrdinalIgnoreCase)
        || name.Contains(BleStethoContract.DefaultDeviceName, StringComparison.OrdinalIgnoreCase)
        || name.Contains("StethoMonitor", StringComparison.OrdinalIgnoreCase);

      if (nameMatches)
      {
        discovered.TrySetResult(candidate);
      }
    }

    _adapter.DeviceDiscovered += OnDeviceDiscovered;
    try
    {
      DiagnosticLog?.Invoke(this, $"[BLE] Scanning for '{_deviceName}'...");
      _adapter.ScanTimeout = DefaultScanTimeoutMs;

      using CancellationTokenSource scanCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
      Task scanTask = _adapter.StartScanningForDevicesAsync(cancellationToken: scanCts.Token);

      Task completed = await Task.WhenAny(discovered.Task, scanTask).ConfigureAwait(false);
      if (completed == discovered.Task)
      {
        scanCts.Cancel();
        if (_adapter.IsScanning)
        {
          try { await _adapter.StopScanningForDevicesAsync().ConfigureAwait(false); } catch { }
        }
      }
      else
      {
        try { await scanTask.ConfigureAwait(false); } catch (OperationCanceledException) when (!ct.IsCancellationRequested) { }
      }

      if (!discovered.Task.IsCompletedSuccessfully)
      {
        throw new TimeoutException($"BLE device '{_deviceName}' not found within {DefaultScanTimeoutMs / 1000}s.");
      }

      IDevice device = await discovered.Task.ConfigureAwait(false);
      DiagnosticLog?.Invoke(this, $"[BLE] Connecting to '{device.Name}' ({device.Id})...");
      await _adapter.ConnectToDeviceAsync(device, cancellationToken: ct).ConfigureAwait(false);
      return device;
    }
    finally
    {
      _adapter.DeviceDiscovered -= OnDeviceDiscovered;
      if (_adapter.IsScanning)
      {
        try { await _adapter.StopScanningForDevicesAsync().ConfigureAwait(false); } catch { }
      }
    }
  }

  private async Task CleanupInternalAsync(bool sendStopCommand)
  {
    bool wasConnected = _isConnected;
    _isConnected = false;

    _adapter.DeviceDisconnected -= OnAdapterDeviceDisconnected;
    _adapter.DeviceConnectionLost -= OnAdapterDeviceConnectionLost;

    if (sendStopCommand && _controlChar is { CanWrite: true })
    {
      try
      {
        byte[] stopCmd = BleStethoContract.BuildStopCommand();
        await _controlChar.WriteAsync(stopCmd).ConfigureAwait(false);
        DiagnosticLog?.Invoke(this, "[BLE] Sent STOP command.");
      }
      catch
      {
      }
    }

    if (_audioChar is not null)
    {
      _audioChar.ValueUpdated -= OnAudioValueUpdated;
      try { await _audioChar.StopUpdatesAsync().ConfigureAwait(false); } catch { }
      _audioChar = null;
    }

    if (_statusChar is not null)
    {
      _statusChar.ValueUpdated -= OnStatusValueUpdated;
      try { await _statusChar.StopUpdatesAsync().ConfigureAwait(false); } catch { }
      _statusChar = null;
    }

    _controlChar = null;

    if (_device is not null)
    {
      IDevice device = _device;
      _device = null;
      try { await _adapter.DisconnectDeviceAsync(device).ConfigureAwait(false); } catch { }
    }

    if (wasConnected)
    {
      ConnectionStateChanged?.Invoke(this, false);
    }
  }

  private void OnAdapterDeviceDisconnected(object? sender, DeviceEventArgs args)
  {
    HandleDeviceDisconnect(args.Device, reason: "disconnected");
  }

  private void OnAdapterDeviceConnectionLost(object? sender, DeviceErrorEventArgs args)
  {
    string reason = string.IsNullOrWhiteSpace(args.ErrorMessage)
      ? "connection lost"
      : $"connection lost ({args.ErrorMessage})";
    HandleDeviceDisconnect(args.Device, reason);
  }

  private void HandleDeviceDisconnect(IDevice? disconnectedDevice, string reason)
  {
    if (_device is null || disconnectedDevice is null || disconnectedDevice.Id != _device.Id)
    {
      return;
    }

    if (_isConnected)
    {
      _isConnected = false;
      DiagnosticLog?.Invoke(this, $"[BLE] Device '{disconnectedDevice.Name}' {reason}.");
      ConnectionStateChanged?.Invoke(this, false);
    }
  }

  private void OnAudioValueUpdated(object? sender, CharacteristicUpdatedEventArgs args)
  {
    byte[]? data = args.Characteristic.Value;
    if (data is null || data.Length == 0)
    {
      return;
    }

    long count = Interlocked.Increment(ref _packetCount);
    DateTime now = DateTime.UtcNow;
    if ((now - _lastDiagLogUtc).TotalSeconds >= 2.0)
    {
      _lastDiagLogUtc = now;
      DiagnosticLog?.Invoke(this, $"[BLE] Audio pkts={count}, len={data.Length}B");
    }

    if (BleStethoContract.TryParseAudioPacket(data, _activeSampleRateHz, _activeChannel, out AudioFrame? frame)
        && frame is not null)
    {
      FrameReceived?.Invoke(this, frame);
    }
  }

  private void OnStatusValueUpdated(object? sender, CharacteristicUpdatedEventArgs args)
  {
    TryHandleStatusBytes(args.Characteristic.Value);
  }

  private void TryHandleStatusBytes(byte[]? data)
  {
    if (data is null || data.Length == 0)
    {
      return;
    }

    string json = Encoding.UTF8.GetString(data).TrimEnd('\0');
    if (BleStethoContract.TryParseStatusJson(json, out DeviceStatus? status) && status is not null)
    {
      if (status.SampleRateHz is 8000 or 16000)
      {
        _activeSampleRateHz = status.SampleRateHz;
      }

      StatusReceived?.Invoke(this, status);
    }
  }
}
