using StethoMonitor.Core.Models;

namespace StethoMonitor.Config;

public sealed class StethoMonitorSettings
{
  public DeviceSettings Device { get; set; } = new();
  public SmtpSettings Smtp { get; set; } = new();
}

public sealed class DeviceSettings
{
  public string TransportType { get; set; } = "Simulated";
  public string BleDeviceName { get; set; } = "StethoMonitor-S3";
  public string SerialPort { get; set; } = "COM5";
  public int SerialBaud { get; set; } = 921600;
  public int DefaultSampleRateHz { get; set; } = 16000;
  public string DefaultSensor { get; set; } = "ICS-43434";
  public double DisplayGain { get; set; } = 2.0;
  public bool AutoRecordOnConnect { get; set; } = false;

  public ConnectionTransportType GetTransportTypeEnum()
  {
    if (Enum.TryParse<ConnectionTransportType>(TransportType, ignoreCase: true, out var parsed))
    {
      return parsed;
    }

    return ConnectionTransportType.Simulated;
  }

  public SensorChannel GetDefaultSensorChannel()
  {
    string normalized = (DefaultSensor ?? string.Empty).Trim();
    if (normalized.Contains("40730", StringComparison.OrdinalIgnoreCase)
        || normalized.Contains("PCM1808", StringComparison.OrdinalIgnoreCase)
        || normalized.Equals("Analog", StringComparison.OrdinalIgnoreCase))
    {
      return SensorChannel.Ics40730Analog;
    }

    if (normalized.Contains("Dual", StringComparison.OrdinalIgnoreCase))
    {
      return SensorChannel.Dual;
    }

    if (normalized.Contains("INMP441", StringComparison.OrdinalIgnoreCase))
    {
      return SensorChannel.Inmp441Legacy;
    }

    return SensorChannel.Ics43434Digital;
  }
}

public sealed class SmtpSettings
{
  public string Host { get; set; } = "smtp.gmail.com";
  public int Port { get; set; } = 587;
  public bool UseSsl { get; set; } = true;
  public string User { get; set; } = string.Empty;
  public string Password { get; set; } = string.Empty;
  public string RecipientEmail { get; set; } = string.Empty;
}
