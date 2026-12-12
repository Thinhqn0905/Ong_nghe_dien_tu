using StethoMonitor.Views;

namespace StethoMonitor;

public partial class App : Application
{
    public App(MainPage mainPage)
    {
        InitializeComponent();

        // Enforce light clinical pure-white theme
        UserAppTheme = AppTheme.Light;

        MainPage = new NavigationPage(mainPage)
        {
            BarBackgroundColor = Colors.White,
            BarTextColor = Color.FromArgb("#0F172A")
        };
    }
}
