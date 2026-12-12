using Microsoft.Extensions.DependencyInjection;
using StethoMonitor.Views;

namespace StethoMonitor;

public partial class App : Application
{
    public App(IServiceProvider services)
    {
        InitializeComponent();

        // Enforce light clinical pure-white theme
        UserAppTheme = AppTheme.Light;

        MainPage mainPage = services.GetRequiredService<MainPage>();
        MainPage = new NavigationPage(mainPage)
        {
            BarBackgroundColor = Colors.White,
            BarTextColor = Color.FromArgb("#0F172A")
        };
    }

    protected override Window CreateWindow(IActivationState? activationState)
    {
        Window window = base.CreateWindow(activationState);
        window.Title = "StethoMonitor — Ống nghe điện tử ESP32-S3";
        window.MinimumWidth = 360;
        window.MinimumHeight = 640;
        return window;
    }
}
