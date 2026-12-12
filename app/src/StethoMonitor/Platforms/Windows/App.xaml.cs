using System;
using System.IO;

namespace StethoMonitor.WinUI;

public partial class App : MauiWinUIApplication
{
  public App()
  {
    this.InitializeComponent();
    this.UnhandledException += (_, e) =>
    {
      try
      {
        string logPath = Path.Combine(Path.GetTempPath(), "stetho_startup_error.log");
        File.WriteAllText(logPath, $"{DateTime.Now:O}\n{e.Message}\n{e.Exception}");
      }
      catch { }
    };
  }

  protected override MauiApp CreateMauiApp() => MauiProgram.CreateMauiApp();
}
