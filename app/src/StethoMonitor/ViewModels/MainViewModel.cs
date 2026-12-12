using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StethoMonitor.Config;
using StethoMonitor.Core.Models;
using StethoMonitor.Services.Transport;
using StethoMonitor.Views;

namespace StethoMonitor.ViewModels;

public partial class MainViewModel : ObservableObject
{
    private readonly StethoMonitorSettings _settings;
    private readonly StethoConnectionManager _connectionManager;
    private readonly IServiceProvider _serviceProvider;

    public MainViewModel(
        StethoMonitorSettings settings,
        StethoConnectionManager connectionManager,
        AuscultationViewModel auscultation,
        SpectrumViewModel spectrum,
        RecordingsViewModel recordings,
        IServiceProvider serviceProvider)
    {
        _settings = settings;
        _connectionManager = connectionManager;
        Auscultation = auscultation;
        Spectrum = spectrum;
        Recordings = recordings;
        _serviceProvider = serviceProvider;

        _sensorBadgeText = Auscultation.SensorLabel;
        _transportBadgeText = _settings.Device.TransportType;

        _connectionManager.FrameReceived += OnFrameReceived;
        _connectionManager.StatusReceived += OnStatusReceived;
        _connectionManager.ConnectionStateChanged += OnConnectionStateChanged;
        _connectionManager.DiagnosticLog += OnDiagnosticLog;

        Auscultation.ProcessedFrameReady += Spectrum.IngestProcessedFrame;
        Auscultation.RecordingSaved += () => MainThread.BeginInvokeOnMainThread(Recordings.Refresh);
        Auscultation.SensorSwitchRequested += OnSensorSwitchRequestedAsync;
    }

    public AuscultationViewModel Auscultation { get; }
    public SpectrumViewModel Spectrum { get; }
    public RecordingsViewModel Recordings { get; }

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsAuscultationTab))]
    [NotifyPropertyChangedFor(nameof(IsSpectrumTab))]
    [NotifyPropertyChangedFor(nameof(IsRecordingsTab))]
    private int _activeTabIndex;

    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(ConnectButtonText))]
    [NotifyPropertyChangedFor(nameof(ConnectionStatusText))]
    [NotifyPropertyChangedFor(nameof(ConnectionPillBg))]
    [NotifyPropertyChangedFor(nameof(ConnectionPillBorder))]
    [NotifyPropertyChangedFor(nameof(ConnectionTextColor))]
    [NotifyPropertyChangedFor(nameof(ConnectionDotColor))]
    private bool _isConnected;

    [ObservableProperty]
    private bool _isConnecting;

    [ObservableProperty]
    private string _sensorBadgeText = "ICS-43434";

    [ObservableProperty]
    private string _transportBadgeText = "Simulated";

    [ObservableProperty]
    private string _batteryText = "-- V";

    [ObservableProperty]
    private Color _batteryPillBg = Color.FromArgb("#F0FDF4");

    [ObservableProperty]
    private Color _batteryPillBorder = Color.FromArgb("#BBF7D0");

    [ObservableProperty]
    private Color _batteryTextColor = Color.FromArgb("#16A34A");

    public bool IsAuscultationTab => ActiveTabIndex == 0;
    public bool IsSpectrumTab => ActiveTabIndex == 1;
    public bool IsRecordingsTab => ActiveTabIndex == 2;

    public string ConnectButtonText => IsConnecting
        ? "Đang kết nối..."
        : (IsConnected ? "Ngắt kết nối" : "Kết nối");

    public string ConnectionStatusText => IsConnected ? "Đã kết nối" : "Chưa kết nối";

    public Color ConnectionPillBg => IsConnected ? Color.FromArgb("#F0FDF4") : Color.FromArgb("#F1F5F9");
    public Color ConnectionPillBorder => IsConnected ? Color.FromArgb("#BBF7D0") : Color.FromArgb("#CBD5E1");
    public Color ConnectionTextColor => IsConnected ? Color.FromArgb("#16A34A") : Color.FromArgb("#475569");
    public Color ConnectionDotColor => IsConnected ? Color.FromArgb("#16A34A") : Color.FromArgb("#94A3B8");

    [RelayCommand]
    private void SelectTab(string tabIndexStr)
    {
        if (int.TryParse(tabIndexStr, out int index) && index is >= 0 and <= 2)
        {
            ActiveTabIndex = index;
            if (index == 2)
            {
                Recordings.Refresh();
            }
        }
    }

    [RelayCommand]
    private async Task ToggleConnectAsync()
    {
        if (IsConnecting)
        {
            return;
        }

        if (IsConnected)
        {
            await _connectionManager.DisconnectAsync();
            Spectrum.Reset();
            return;
        }

        await ConnectCurrentAsync();
    }

    private async Task ConnectCurrentAsync()
    {
        IsConnecting = true;
        OnPropertyChanged(nameof(ConnectButtonText));
        try
        {
            _connectionManager.UpdateSettings(_settings.Device);
            ConnectionTransportType transportType = _settings.Device.GetTransportTypeEnum();

            if (transportType == ConnectionTransportType.Ble)
            {
                bool granted = await EnsureBlePermissionsAsync();
                if (!granted)
                {
                    IsConnected = false;
                    return;
                }
            }

            TransportBadgeText = transportType.ToString();
            SensorBadgeText = Auscultation.SensorLabel;

            await _connectionManager.ConnectAsync(
                transportType,
                Auscultation.SelectedMode,
                Auscultation.SampleRateHz,
                Auscultation.SelectedSensor);

            if (_settings.Device.AutoRecordOnConnect && !Auscultation.IsRecording)
            {
                Auscultation.StartRecording();
            }
        }
        catch (Exception ex)
        {
            Auscultation.AddLog($"Kết nối thất bại ({_settings.Device.TransportType}): {ex.Message}");
            IsConnected = false;
        }
        finally
        {
            IsConnecting = false;
            OnPropertyChanged(nameof(ConnectButtonText));
        }
    }

    [RelayCommand]
    private async Task CycleTransportAsync()
    {
        if (IsConnecting)
        {
            return;
        }

        if (IsConnected)
        {
            await _connectionManager.DisconnectAsync();
            Spectrum.Reset();
        }

        ConnectionTransportType current = _settings.Device.GetTransportTypeEnum();
#if WINDOWS
        ConnectionTransportType next = current switch
        {
            ConnectionTransportType.Simulated => ConnectionTransportType.Ble,
            ConnectionTransportType.Ble => ConnectionTransportType.Serial,
            _ => ConnectionTransportType.Simulated
        };
#else
        ConnectionTransportType next = current == ConnectionTransportType.Simulated
            ? ConnectionTransportType.Ble
            : ConnectionTransportType.Simulated;
#endif
        _settings.Device.TransportType = next.ToString();
        PreferencesSettingsStore.Save(_settings);
        _connectionManager.UpdateSettings(_settings.Device);
        TransportBadgeText = next.ToString();
        Auscultation.AddLog($"Đã chuyển giao thức kết nối sang: {next}");
    }

#if ANDROID || IOS
    private async Task<bool> EnsureBlePermissionsAsync()
    {
        PermissionStatus btStatus = await MainThread.InvokeOnMainThreadAsync(
            () => Permissions.RequestAsync<Permissions.Bluetooth>());
        if (btStatus != PermissionStatus.Granted)
        {
            Auscultation.AddLog("Chưa được cấp quyền Bluetooth để quét ESP32-S3.");
            return false;
        }

#if ANDROID
        if (!OperatingSystem.IsAndroidVersionAtLeast(31))
        {
            PermissionStatus locStatus = await MainThread.InvokeOnMainThreadAsync(
                () => Permissions.RequestAsync<Permissions.LocationWhenInUse>());
            if (locStatus != PermissionStatus.Granted)
            {
                Auscultation.AddLog("Android <= 11 cần quyền Vị trí để quét thiết bị BLE.");
                return false;
            }
        }
#endif
        return true;
    }
#else
    private Task<bool> EnsureBlePermissionsAsync() => Task.FromResult(true);
#endif

    private async Task OnSensorSwitchRequestedAsync(SensorChannel newChannel)
    {
        SensorBadgeText = Auscultation.SensorLabel;
        if (IsConnected)
        {
            await ConnectCurrentAsync();
        }
    }

    [RelayCommand]
    private async Task OpenSettingsAsync()
    {
        SettingsPage page = _serviceProvider.GetRequiredService<SettingsPage>();
        if (page.BindingContext is SettingsViewModel settingsVm)
        {
            settingsVm.SettingsSaved += () =>
            {
                MainThread.BeginInvokeOnMainThread(() =>
                {
                    Auscultation.ApplySettings(_settings.Device);
                    TransportBadgeText = _settings.Device.TransportType;
                    SensorBadgeText = Auscultation.SensorLabel;
                });
            };
        }

        if (Application.Current?.MainPage?.Navigation is INavigation nav)
        {
            await nav.PushAsync(page);
        }
    }

    [RelayCommand]
    private Task ToggleRecordingAsync() => Auscultation.ToggleRecordingAsync();

    [RelayCommand]
    private Task ExportWavAsync() => Auscultation.ExportWavAsync();

    private void OnFrameReceived(object? sender, AudioFrame frame)
    {
        Auscultation.ProcessIncomingFrame(frame);
    }

    private void OnStatusReceived(object? sender, DeviceStatus status)
    {
        Auscultation.UpdateDeviceStatus(status);
        Spectrum.UpdateDeviceStatus(status);

        MainThread.BeginInvokeOnMainThread(() =>
        {
            if (!string.IsNullOrWhiteSpace(status.Sensor) && !status.Sensor.Equals("UNKNOWN", StringComparison.OrdinalIgnoreCase))
            {
                SensorBadgeText = status.Sensor.ToUpperInvariant() switch
                {
                    "ICS43434" => "ICS-43434",
                    "PCM1808" => "ICS-40730",
                    "DUAL" => "DUAL",
                    _ => status.Sensor
                };
            }

            if (status.VbatMv > 0)
            {
                double volts = status.VbatMv / 1000.0;
                bool isHealthy = status.VbatMv > 4100 &&
                    !status.VbatState.Equals("WARN", StringComparison.OrdinalIgnoreCase) &&
                    !status.VbatState.Equals("STOP", StringComparison.OrdinalIgnoreCase);

                BatteryText = isHealthy ? $"{volts:F2} V" : $"{volts:F2} V ({status.VbatState})";
                BatteryPillBg = isHealthy ? Color.FromArgb("#F0FDF4") : Color.FromArgb("#F1F5F9");
                BatteryPillBorder = isHealthy ? Color.FromArgb("#BBF7D0") : Color.FromArgb("#94A3B8");
                BatteryTextColor = isHealthy ? Color.FromArgb("#16A34A") : Color.FromArgb("#0F172A");
            }
            else
            {
                BatteryText = "USB";
                BatteryPillBg = Color.FromArgb("#F0F9FF");
                BatteryPillBorder = Color.FromArgb("#BAE6FD");
                BatteryTextColor = Color.FromArgb("#0284C7");
            }
        });
    }

    private void OnConnectionStateChanged(object? sender, bool connected)
    {
        MainThread.BeginInvokeOnMainThread(() =>
        {
            IsConnected = connected;
        });

        Auscultation.OnConnectionChanged(connected);
    }

    private void OnDiagnosticLog(object? sender, string message)
    {
        Auscultation.AddLog(message);
    }
}
