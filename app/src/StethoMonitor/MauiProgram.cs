using CommunityToolkit.Maui;
using CommunityToolkit.Maui.Storage;
using SkiaSharp.Views.Maui.Controls.Hosting;
using StethoMonitor.Config;
using StethoMonitor.Services.Audio;
using StethoMonitor.Services.Export;
using StethoMonitor.Services.Transport;
using StethoMonitor.ViewModels;
using StethoMonitor.Views;

namespace StethoMonitor;

public static class MauiProgram
{
    public static MauiApp CreateMauiApp()
    {
        var builder = MauiApp.CreateBuilder();

        builder
            .UseMauiApp<App>()
            .UseMauiCommunityToolkit()
            .UseSkiaSharp();

        // Configuration & settings singleton
        StethoMonitorSettings settings = PreferencesSettingsStore.Load();
        builder.Services.AddSingleton(settings);

        // Platform & application services
        builder.Services.AddSingleton<IFileSaver>(_ => FileSaver.Default);
        builder.Services.AddSingleton<IAudioPlaybackService, WavAudioPlaybackService>();
        builder.Services.AddSingleton(sp =>
            new StethoConnectionManager(sp.GetRequiredService<StethoMonitorSettings>().Device));
        builder.Services.AddSingleton(sp =>
            new EmailExporter(sp.GetRequiredService<StethoMonitorSettings>().Smtp));

        // ViewModels
        builder.Services.AddSingleton<AuscultationViewModel>();
        builder.Services.AddSingleton<SpectrumViewModel>();
        builder.Services.AddSingleton<RecordingsViewModel>();
        builder.Services.AddSingleton<MainViewModel>();
        builder.Services.AddTransient<SettingsViewModel>();

        // Pages & Views
        builder.Services.AddSingleton<MainPage>();
        builder.Services.AddTransient<SettingsPage>();

        return builder.Build();
    }
}
