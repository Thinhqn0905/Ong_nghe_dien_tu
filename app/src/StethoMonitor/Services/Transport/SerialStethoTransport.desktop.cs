#if WINDOWS
using System.IO.Ports;
using System.Text;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Transport;

/// <summary>
/// Windows USB Serial / UART transport supporting both ESP32-S3 USB CDC I2S5 capture
/// ('S'/'D'/'A' start, 'Q' stop) and direct UART1 I2S2..I2S4 streaming via WireProtocolDecoder.
/// </summary>
public sealed class SerialStethoTransport : IStethoTransport
{
  private const int ReadBufferSize = 65536;
  private const int ChunkSize = 4096;

  private readonly string _portName;
  private readonly int _baudRate;
  private readonly TimeSpan _reconnectDelay;
  private readonly WireProtocolDecoder _decoder = new();

  private CancellationTokenSource? _cts;
  private Task? _readTask;
  private SerialPort? _port;

  private volatile bool _isConnected;
  private volatile bool _isRunning;
  private AuscultationMode _mode = AuscultationMode.Heart;
  private SensorChannel _sensor = SensorChannel.Ics43434Digital;
  private sbyte _gainDb;

  public SerialStethoTransport(string portName, int baudRate = 921600, TimeSpan? reconnectDelay = null)
  {
    _portName = string.IsNullOrWhiteSpace(portName) ? "COM5" : portName.Trim();
    _baudRate = baudRate > 0 ? baudRate : 921600;
    _reconnectDelay = reconnectDelay ?? TimeSpan.FromSeconds(2);
  }

  public string Name => $"Serial ({_portName} @ {_baudRate})";
  public bool IsConnected => _isConnected;

  public event EventHandler<AudioFrame>? FrameReceived;
  public event EventHandler<DeviceStatus>? StatusReceived;
  public event EventHandler<bool>? ConnectionStateChanged;
  public event EventHandler<string>? DiagnosticLog;

  public static string[] GetAvailablePorts()
  {
    try
    {
      return SerialPort.GetPortNames();
    }
    catch
    {
      return Array.Empty<string>();
    }
  }

  public Task StartAsync(
    AuscultationMode mode,
    int sampleRateHz,
    SensorChannel sensor,
    CancellationToken ct = default)
  {
    if (_isRunning)
    {
      return Task.CompletedTask;
    }

    _mode = mode;
    _sensor = sensor;
    _decoder.Reset();
    _isRunning = true;

    _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
    _readTask = Task.Run(() => ReadLoopAsync(_cts.Token), CancellationToken.None);
    DiagnosticLog?.Invoke(this, $"[Serial] Starting reader on {_portName} @ {_baudRate} (sensor={sensor}, mode={mode}).");
    return Task.CompletedTask;
  }

  public async Task StopAsync()
  {
    if (!_isRunning && _port is null)
    {
      return;
    }

    _isRunning = false;

    TrySendStopCommand();

    if (_cts is not null)
    {
      try { _cts.Cancel(); } catch { }
    }

    if (_readTask is not null)
    {
      try
      {
        await _readTask.ConfigureAwait(false);
      }
      catch (OperationCanceledException)
      {
      }
      _readTask = null;
    }

    _cts?.Dispose();
    _cts = null;

    ClosePort();
    SetConnected(false);
    DiagnosticLog?.Invoke(this, $"[Serial] Stopped {_portName}.");
  }

  public Task SendModeAsync(AuscultationMode mode, CancellationToken ct = default)
  {
    _mode = mode;
    DiagnosticLog?.Invoke(this, $"[Serial] Auscultation mode set to {mode} (host-side DSP filtering).");
    return Task.CompletedTask;
  }

  public Task SendGainAsync(sbyte gainDb, CancellationToken ct = default)
  {
    _gainDb = (sbyte)Math.Clamp((int)gainDb, -12, 24);
    DiagnosticLog?.Invoke(this, $"[Serial] Gain set to {_gainDb} dB (host-side scaling).");
    return Task.CompletedTask;
  }

  public async ValueTask DisposeAsync()
  {
    await StopAsync().ConfigureAwait(false);
  }

  private async Task ReadLoopAsync(CancellationToken token)
  {
    byte[] buffer = new byte[ChunkSize];
    DateTime lastStatusEmitUtc = DateTime.MinValue;
    DateTime lastErrorLogUtc = DateTime.MinValue;
    uint lastLoggedCrcErrors = 0;
    uint lastLoggedHeaderErrors = 0;

    while (!token.IsCancellationRequested)
    {
      if (!EnsureOpen())
      {
        await DelaySafeAsync(_reconnectDelay, token).ConfigureAwait(false);
        continue;
      }

      try
      {
        SerialPort? port = _port;
        if (port is null || !port.IsOpen)
        {
          continue;
        }

        int bytesRead = await port.BaseStream.ReadAsync(buffer.AsMemory(0, buffer.Length), token).ConfigureAwait(false);
        if (bytesRead <= 0)
        {
          continue;
        }

        IReadOnlyList<AudioFrame> frames = _decoder.Feed(buffer.AsSpan(0, bytesRead));
        for (int i = 0; i < frames.Count; i++)
        {
          FrameReceived?.Invoke(this, frames[i]);
        }

        DateTime now = DateTime.UtcNow;
        if (_decoder.LastStatus is DeviceStatus status && (now - lastStatusEmitUtc).TotalMilliseconds >= 500)
        {
          lastStatusEmitUtc = now;
          StatusReceived?.Invoke(this, status with { Mode = _mode });
        }

        if ((_decoder.CrcErrors != lastLoggedCrcErrors || _decoder.HeaderErrors != lastLoggedHeaderErrors)
            && (now - lastErrorLogUtc).TotalSeconds >= 2.0)
        {
          lastErrorLogUtc = now;
          lastLoggedCrcErrors = _decoder.CrcErrors;
          lastLoggedHeaderErrors = _decoder.HeaderErrors;
          DiagnosticLog?.Invoke(
            this,
            $"[Serial] Wire sync stats: CrcErrors={_decoder.CrcErrors}, HeaderErrors={_decoder.HeaderErrors}");
        }
      }
      catch (OperationCanceledException)
      {
        break;
      }
      catch (TimeoutException)
      {
      }
      catch (IOException ex)
      {
        DiagnosticLog?.Invoke(this, $"[Serial] I/O error on {_portName}: {ex.Message}. Reconnecting...");
        HandleDisconnect();
        await DelaySafeAsync(_reconnectDelay, token).ConfigureAwait(false);
      }
      catch (InvalidOperationException ex)
      {
        DiagnosticLog?.Invoke(this, $"[Serial] Port state error on {_portName}: {ex.Message}. Reconnecting...");
        HandleDisconnect();
        await DelaySafeAsync(_reconnectDelay, token).ConfigureAwait(false);
      }
    }

    TrySendStopCommand();
    ClosePort();
    _isRunning = false;
    SetConnected(false);
  }

  private bool EnsureOpen()
  {
    if (_port is { IsOpen: true })
    {
      return true;
    }

    try
    {
      ClosePort();
      _decoder.Reset();

      SerialPort port = new(_portName, _baudRate)
      {
        ReadBufferSize = ReadBufferSize,
        ReadTimeout = 500,
        WriteTimeout = 500,
        DtrEnable = false,
        RtsEnable = false,
        Encoding = Encoding.ASCII
      };

      port.Open();
      port.DiscardInBuffer();
      _port = port;

      SendStartCommand(port, _sensor);
      SetConnected(true);
      DiagnosticLog?.Invoke(this, $"[Serial] Opened {_portName} @ {_baudRate}.");
      return true;
    }
    catch (Exception ex)
    {
      DiagnosticLog?.Invoke(this, $"[Serial] Waiting for {_portName}: {ex.Message}");
      SetConnected(false);
      return false;
    }
  }

  private void SendStartCommand(SerialPort port, SensorChannel sensor)
  {
    // ESP32-S3 USB CDC I2S5 capture accepts:
    //   'S' = Dual capture (ICS-43434 + ICS-40730/PCM1808)
    //   'D' = Digital only (ICS-43434)
    //   'A' = Analog only  (ICS-40730/PCM1808)
    // UART1 I2S2..I2S4 streams ignore incoming TX bytes and stream frames directly.
    byte cmd = sensor switch
    {
      SensorChannel.Dual => (byte)'S',
      SensorChannel.Ics40730Analog => (byte)'A',
      _ => (byte)'D'
    };

    try
    {
      port.Write(new[] { cmd }, 0, 1);
      DiagnosticLog?.Invoke(this, $"[Serial] Sent capture start command '{(char)cmd}' (I2S5 USB CDC / I2S2-I2S4 listen).");
    }
    catch (Exception ex)
    {
      DiagnosticLog?.Invoke(this, $"[Serial] Start command write note (safe for RX-only UART1): {ex.Message}");
    }
  }

  private void TrySendStopCommand()
  {
    try
    {
      if (_port is { IsOpen: true })
      {
        _port.Write(new[] { (byte)'Q' }, 0, 1);
      }
    }
    catch
    {
    }
  }

  private void HandleDisconnect()
  {
    ClosePort();
    SetConnected(false);
  }

  private void ClosePort()
  {
    SerialPort? port = Interlocked.Exchange(ref _port, null);
    if (port is null)
    {
      return;
    }

    try
    {
      if (port.IsOpen)
      {
        port.Close();
      }
    }
    catch
    {
    }
    finally
    {
      port.Dispose();
    }
  }

  private void SetConnected(bool connected)
  {
    if (_isConnected == connected)
    {
      return;
    }

    _isConnected = connected;
    ConnectionStateChanged?.Invoke(this, connected);
  }

  private static async Task DelaySafeAsync(TimeSpan delay, CancellationToken token)
  {
    try
    {
      await Task.Delay(delay, token).ConfigureAwait(false);
    }
    catch (OperationCanceledException)
    {
    }
  }
}
#endif
