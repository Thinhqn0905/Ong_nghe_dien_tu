using System.Text.Json;
using Microsoft.Maui.Storage;

namespace StethoMonitor.Config;

public static class PreferencesSettingsStore
{
  private const string TransportTypeKey = "stetho_transport_type";
  private const string BleDeviceNameKey = "stetho_ble_device_name";
  private const string SerialPortKey = "stetho_serial_port";
  private const string SerialBaudKey = "stetho_serial_baud";
  private const string DefaultSampleRateHzKey = "stetho_default_sample_rate_hz";
  private const string DefaultSensorKey = "stetho_default_sensor";
  private const string DisplayGainKey = "stetho_display_gain";
  private const string AutoRecordOnConnectKey = "stetho_auto_record_on_connect";

  private const string SmtpHostKey = "stetho_smtp_host";
  private const string SmtpPortKey = "stetho_smtp_port";
  private const string SmtpUseSslKey = "stetho_smtp_ssl";
  private const string SmtpUserKey = "stetho_smtp_user";
  private const string SmtpPassKey = "stetho_smtp_pass";
  private const string EmailToKey = "stetho_email_to";

  public static StethoMonitorSettings Load()
  {
    StethoMonitorSettings defaults = LoadDefaults();

    return new StethoMonitorSettings
    {
      Device = new DeviceSettings
      {
        TransportType = Preferences.Get(TransportTypeKey, defaults.Device.TransportType),
        BleDeviceName = Preferences.Get(BleDeviceNameKey, defaults.Device.BleDeviceName),
        SerialPort = Preferences.Get(SerialPortKey, defaults.Device.SerialPort),
        SerialBaud = Preferences.Get(SerialBaudKey, defaults.Device.SerialBaud),
        DefaultSampleRateHz = NormalizeSampleRate(Preferences.Get(DefaultSampleRateHzKey, defaults.Device.DefaultSampleRateHz)),
        DefaultSensor = Preferences.Get(DefaultSensorKey, defaults.Device.DefaultSensor),
        DisplayGain = Math.Clamp(Preferences.Get(DisplayGainKey, defaults.Device.DisplayGain), 0.25, 16.0),
        AutoRecordOnConnect = Preferences.Get(AutoRecordOnConnectKey, defaults.Device.AutoRecordOnConnect)
      },
      Smtp = new SmtpSettings
      {
        Host = Preferences.Get(SmtpHostKey, defaults.Smtp.Host),
        Port = Preferences.Get(SmtpPortKey, defaults.Smtp.Port),
        UseSsl = Preferences.Get(SmtpUseSslKey, defaults.Smtp.UseSsl),
        User = Preferences.Get(SmtpUserKey, defaults.Smtp.User),
        Password = Preferences.Get(SmtpPassKey, defaults.Smtp.Password),
        RecipientEmail = Preferences.Get(EmailToKey, defaults.Smtp.RecipientEmail)
      }
    };
  }

  public static void Save(StethoMonitorSettings settings)
  {
    ArgumentNullException.ThrowIfNull(settings);

    Preferences.Set(TransportTypeKey, settings.Device.TransportType ?? "Simulated");
    Preferences.Set(BleDeviceNameKey, string.IsNullOrWhiteSpace(settings.Device.BleDeviceName)
      ? "StethoMonitor-S3"
      : settings.Device.BleDeviceName.Trim());
    Preferences.Set(SerialPortKey, string.IsNullOrWhiteSpace(settings.Device.SerialPort)
      ? "COM5"
      : settings.Device.SerialPort.Trim());
    Preferences.Set(SerialBaudKey, settings.Device.SerialBaud > 0 ? settings.Device.SerialBaud : 921600);
    Preferences.Set(DefaultSampleRateHzKey, NormalizeSampleRate(settings.Device.DefaultSampleRateHz));
    Preferences.Set(DefaultSensorKey, string.IsNullOrWhiteSpace(settings.Device.DefaultSensor)
      ? "ICS-43434"
      : settings.Device.DefaultSensor.Trim());
    Preferences.Set(DisplayGainKey, Math.Clamp(settings.Device.DisplayGain, 0.25, 16.0));
    Preferences.Set(AutoRecordOnConnectKey, settings.Device.AutoRecordOnConnect);

    Preferences.Set(SmtpHostKey, settings.Smtp.Host ?? string.Empty);
    Preferences.Set(SmtpPortKey, settings.Smtp.Port > 0 ? settings.Smtp.Port : 587);
    Preferences.Set(SmtpUseSslKey, settings.Smtp.UseSsl);
    Preferences.Set(SmtpUserKey, settings.Smtp.User ?? string.Empty);
    Preferences.Set(SmtpPassKey, settings.Smtp.Password ?? string.Empty);
    Preferences.Set(EmailToKey, settings.Smtp.RecipientEmail ?? string.Empty);
  }

  public static void ResetToDefaults()
  {
    Save(LoadDefaults());
  }

  private static int NormalizeSampleRate(int sampleRateHz) =>
    sampleRateHz == 8000 ? 8000 : 16000;

  private static StethoMonitorSettings LoadDefaults()
  {
    StethoMonitorSettings settings = new();

#if WINDOWS
    string appSettingsPath = Path.Combine(AppContext.BaseDirectory, "Config", "appsettings.json");
    if (!File.Exists(appSettingsPath))
    {
      return settings;
    }

    try
    {
      using FileStream stream = File.OpenRead(appSettingsPath);
      using JsonDocument doc = JsonDocument.Parse(stream);

      if (doc.RootElement.TryGetProperty("Device", out JsonElement device))
      {
        settings.Device.TransportType = device.TryGetProperty("TransportType", out JsonElement transportType)
          ? transportType.GetString() ?? settings.Device.TransportType
          : settings.Device.TransportType;

        settings.Device.BleDeviceName = device.TryGetProperty("BleDeviceName", out JsonElement bleName)
          ? bleName.GetString() ?? settings.Device.BleDeviceName
          : settings.Device.BleDeviceName;

        settings.Device.SerialPort = device.TryGetProperty("SerialPort", out JsonElement serialPort)
          ? serialPort.GetString() ?? settings.Device.SerialPort
          : settings.Device.SerialPort;

        settings.Device.SerialBaud = device.TryGetProperty("SerialBaud", out JsonElement serialBaud)
          ? serialBaud.GetInt32()
          : settings.Device.SerialBaud;

        settings.Device.DefaultSampleRateHz = device.TryGetProperty("DefaultSampleRateHz", out JsonElement fs)
          ? NormalizeSampleRate(fs.GetInt32())
          : settings.Device.DefaultSampleRateHz;

        settings.Device.DefaultSensor = device.TryGetProperty("DefaultSensor", out JsonElement sensor)
          ? sensor.GetString() ?? settings.Device.DefaultSensor
          : settings.Device.DefaultSensor;

        settings.Device.DisplayGain = device.TryGetProperty("DisplayGain", out JsonElement gain)
          ? Math.Clamp(gain.GetDouble(), 0.25, 16.0)
          : settings.Device.DisplayGain;

        settings.Device.AutoRecordOnConnect = device.TryGetProperty("AutoRecordOnConnect", out JsonElement autoRec)
          ? autoRec.GetBoolean()
          : settings.Device.AutoRecordOnConnect;
      }

      if (doc.RootElement.TryGetProperty("Smtp", out JsonElement smtp))
      {
        settings.Smtp.Host = smtp.TryGetProperty("Host", out JsonElement host)
          ? host.GetString() ?? settings.Smtp.Host
          : settings.Smtp.Host;

        settings.Smtp.Port = smtp.TryGetProperty("Port", out JsonElement port)
          ? port.GetInt32()
          : settings.Smtp.Port;

        settings.Smtp.UseSsl = smtp.TryGetProperty("UseSsl", out JsonElement useSsl)
          ? useSsl.GetBoolean()
          : settings.Smtp.UseSsl;

        settings.Smtp.User = smtp.TryGetProperty("User", out JsonElement user)
          ? user.GetString() ?? settings.Smtp.User
          : settings.Smtp.User;

        settings.Smtp.Password = smtp.TryGetProperty("Password", out JsonElement password)
          ? password.GetString() ?? settings.Smtp.Password
          : settings.Smtp.Password;

        settings.Smtp.RecipientEmail = smtp.TryGetProperty("RecipientEmail", out JsonElement recipientEmail)
          ? recipientEmail.GetString() ?? settings.Smtp.RecipientEmail
          : settings.Smtp.RecipientEmail;
      }
    }
    catch
    {
      return settings;
    }
#endif

    return settings;
  }
}
