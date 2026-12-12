using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StethoMonitor.Config;
using StethoMonitor.Services.Transport;

namespace StethoMonitor.ViewModels;

public partial class SettingsViewModel : ObservableObject
{
    private readonly StethoMonitorSettings _settings;
    private readonly StethoConnectionManager _connectionManager;

    public SettingsViewModel(StethoMonitorSettings settings, StethoConnectionManager connectionManager)
    {
        _settings = settings;
        _connectionManager = connectionManager;
        LoadFromSettings(_settings);
    }

    public event Action? SettingsSaved;

    public IReadOnlyList<string> TransportOptions { get; } = ["Simulated", "Ble", "Serial"];
    public IReadOnlyList<int> SampleRateOptions { get; } = [16000, 8000];
    public IReadOnlyList<string> SensorOptions { get; } = ["ICS-43434", "ICS-40730", "Dual", "INMP441"];

    [ObservableProperty]
    private string _transportType = "Simulated";

    [ObservableProperty]
    private string _bleDeviceName = "StethoMonitor-S3";

    [ObservableProperty]
    private string _serialPort = "COM5";

    [ObservableProperty]
    private string _serialBaudText = "921600";

    [ObservableProperty]
    private int _defaultSampleRateHz = 16000;

    [ObservableProperty]
    private string _defaultSensor = "ICS-43434";

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(DisplayGainText))]
    private double _displayGain = 2.0;

    [ObservableProperty]
    private bool _autoRecordOnConnect;

    [ObservableProperty]
    private string _smtpHost = "smtp.gmail.com";

    [ObservableProperty]
    private string _smtpPortText = "587";

    [ObservableProperty]
    private bool _smtpUseSsl = true;

    [ObservableProperty]
    private string _smtpUser = string.Empty;

    [ObservableProperty]
    private string _smtpPassword = string.Empty;

    [ObservableProperty]
    private string _recipientEmail = string.Empty;

    [ObservableProperty]
    private string _statusMessage = string.Empty;

    public string DisplayGainText => $"x{DisplayGain:F1}";

    private void LoadFromSettings(StethoMonitorSettings source)
    {
        TransportType = TransportOptions.Contains(source.Device.TransportType)
            ? source.Device.TransportType
            : "Simulated";
        BleDeviceName = source.Device.BleDeviceName;
        SerialPort = source.Device.SerialPort;
        SerialBaudText = source.Device.SerialBaud.ToString();
        DefaultSampleRateHz = source.Device.DefaultSampleRateHz == 8000 ? 8000 : 16000;
        DefaultSensor = SensorOptions.Contains(source.Device.DefaultSensor)
            ? source.Device.DefaultSensor
            : "ICS-43434";
        DisplayGain = Math.Clamp(source.Device.DisplayGain, 0.5, 8.0);
        AutoRecordOnConnect = source.Device.AutoRecordOnConnect;

        SmtpHost = source.Smtp.Host;
        SmtpPortText = source.Smtp.Port.ToString();
        SmtpUseSsl = source.Smtp.UseSsl;
        SmtpUser = source.Smtp.User;
        SmtpPassword = source.Smtp.Password;
        RecipientEmail = source.Smtp.RecipientEmail;
    }

    [RelayCommand]
    private async Task SaveAsync()
    {
        int baud = int.TryParse(SerialBaudText, out int parsedBaud) && parsedBaud > 0 ? parsedBaud : 921600;
        int smtpPort = int.TryParse(SmtpPortText, out int parsedPort) && parsedPort > 0 ? parsedPort : 587;

        // Mutate shared singleton in place so EmailExporter and ConnectionManager see live updates
        _settings.Device.TransportType = string.IsNullOrWhiteSpace(TransportType) ? "Simulated" : TransportType;
        _settings.Device.BleDeviceName = string.IsNullOrWhiteSpace(BleDeviceName) ? "StethoMonitor-S3" : BleDeviceName.Trim();
        _settings.Device.SerialPort = string.IsNullOrWhiteSpace(SerialPort) ? "COM5" : SerialPort.Trim();
        _settings.Device.SerialBaud = baud;
        _settings.Device.DefaultSampleRateHz = DefaultSampleRateHz == 8000 ? 8000 : 16000;
        _settings.Device.DefaultSensor = string.IsNullOrWhiteSpace(DefaultSensor) ? "ICS-43434" : DefaultSensor;
        _settings.Device.DisplayGain = Math.Clamp(DisplayGain, 0.5, 8.0);
        _settings.Device.AutoRecordOnConnect = AutoRecordOnConnect;

        _settings.Smtp.Host = SmtpHost?.Trim() ?? string.Empty;
        _settings.Smtp.Port = smtpPort;
        _settings.Smtp.UseSsl = SmtpUseSsl;
        _settings.Smtp.User = SmtpUser?.Trim() ?? string.Empty;
        _settings.Smtp.Password = SmtpPassword ?? string.Empty;
        _settings.Smtp.RecipientEmail = RecipientEmail?.Trim() ?? string.Empty;

        PreferencesSettingsStore.Save(_settings);
        _connectionManager.UpdateSettings(_settings.Device);

        StatusMessage = "Đã lưu cấu hình thành công.";
        SettingsSaved?.Invoke();

        if (Application.Current?.MainPage?.Navigation is { NavigationStack.Count: > 1 } nav)
        {
            await nav.PopAsync();
        }
    }

    [RelayCommand]
    private void ScanComPorts()
    {
#if WINDOWS
        try
        {
            string[] ports = System.IO.Ports.SerialPort.GetPortNames();
            if (ports.Length == 0)
            {
                StatusMessage = "Không phát hiện cổng USB Serial/COM nào đang kết nối.";
                return;
            }

            Array.Sort(ports, StringComparer.OrdinalIgnoreCase);
            SerialPort = ports[0];
            StatusMessage = $"Phát hiện cổng COM: {string.Join(", ", ports)} (đã chọn {ports[0]}).";
        }
        catch (Exception ex)
        {
            StatusMessage = $"Lỗi quét cổng COM: {ex.Message}";
        }
#else
        StatusMessage = "Quét cổng USB Serial chỉ hỗ trợ trên Windows.";
#endif
    }

    [RelayCommand]
    private void ResetDefaults()
    {
        PreferencesSettingsStore.ResetToDefaults();
        StethoMonitorSettings defaults = PreferencesSettingsStore.Load();
        LoadFromSettings(defaults);
        StatusMessage = "Đã khôi phục mặc định (nhấn Lưu để áp dụng).";
    }

    [RelayCommand]
    private async Task CancelAsync()
    {
        if (Application.Current?.MainPage?.Navigation is { NavigationStack.Count: > 1 } nav)
        {
            await nav.PopAsync();
        }
    }
}
