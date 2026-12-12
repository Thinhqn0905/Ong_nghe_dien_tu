using SkiaSharp;
using SkiaSharp.Views.Maui;
using SkiaSharp.Views.Maui.Controls;

namespace StethoMonitor.Views.Controls;

/// <summary>
/// Static clinical waveform preview for saved WAV recordings on pure White (#FFFFFF) canvas.
/// Renders Heart recordings in Clinical Blue (#0284C7), Lung in Vital Green (#16A34A), and playback cursor in Green (#16A34A).
/// </summary>
public sealed class RecordingWaveformPreviewView : SKCanvasView
{
    private static readonly SKColor BgWhite = SKColor.Parse("#FFFFFF");
    private static readonly SKColor GridLine = SKColor.Parse("#E2E8F0");
    private static readonly SKColor CenterLine = SKColor.Parse("#CBD5E1");
    private static readonly SKColor AccentNavy = SKColor.Parse("#1E293B");
    private static readonly SKColor AccentBlue = SKColor.Parse("#0284C7");
    private static readonly SKColor AccentGreen = SKColor.Parse("#16A34A");
    private static readonly SKColor TextMuted = SKColor.Parse("#64748B");

    public static readonly BindableProperty SamplesProperty = BindableProperty.Create(
        nameof(Samples), typeof(float[]), typeof(RecordingWaveformPreviewView), null,
        propertyChanged: OnRedrawNeeded);

    public static readonly BindableProperty ModeNameProperty = BindableProperty.Create(
        nameof(ModeName), typeof(string), typeof(RecordingWaveformPreviewView), "Heart",
        propertyChanged: OnRedrawNeeded);

    public static readonly BindableProperty PlaybackProgressProperty = BindableProperty.Create(
        nameof(PlaybackProgress), typeof(double), typeof(RecordingWaveformPreviewView), 0.0,
        propertyChanged: OnRedrawNeeded);

    public RecordingWaveformPreviewView()
    {
        IgnorePixelScaling = false;
    }

    public float[]? Samples
    {
        get => (float[]?)GetValue(SamplesProperty);
        set => SetValue(SamplesProperty, value);
    }

    public string ModeName
    {
        get => (string)GetValue(ModeNameProperty);
        set => SetValue(ModeNameProperty, value);
    }

    public double PlaybackProgress
    {
        get => (double)GetValue(PlaybackProgressProperty);
        set => SetValue(PlaybackProgressProperty, value);
    }

    private static void OnRedrawNeeded(BindableObject bindable, object oldValue, object newValue)
    {
        if (bindable is RecordingWaveformPreviewView view)
        {
            view.InvalidateSurface();
        }
    }

    protected override void OnPaintSurface(SKPaintSurfaceEventArgs e)
    {
        base.OnPaintSurface(e);

        SKCanvas canvas = e.Surface.Canvas;
        int w = e.Info.Width;
        int h = e.Info.Height;
        canvas.Clear(BgWhite);

        if (w <= 16 || h <= 16)
        {
            return;
        }

        float scale = w > 0 && Width > 0 ? Math.Clamp((float)(w / Width), 1f, 3f) : 1f;
        SKRect rect = new(6f * scale, 6f * scale, w - 6f * scale, h - 6f * scale);

        using SKPaint borderPaint = new() { Color = GridLine, StrokeWidth = 1f * scale, Style = SKPaintStyle.Stroke };
        using SKPaint midPaint = new()
        {
            Color = CenterLine,
            StrokeWidth = 1f * scale,
            Style = SKPaintStyle.Stroke,
            PathEffect = SKPathEffect.CreateDash([3f * scale, 3f * scale], 0)
        };

        canvas.DrawRect(rect, borderPaint);
        canvas.DrawLine(rect.Left, rect.MidY, rect.Right, rect.MidY, midPaint);

        float[]? data = Samples;
        if (data is null || data.Length < 2)
        {
            using SKFont emptyFont = new() { Size = 11f * scale };
            using SKPaint emptyPaint = new() { Color = TextMuted, IsAntialias = true };
            canvas.DrawText("Chọn một bản ghi WAV để xem trước dạng sóng & nghe lại", rect.MidX, rect.MidY + 4f * scale, SKTextAlign.Center, emptyFont, emptyPaint);
            return;
        }

        float peak = 0.05f;
        int stride = Math.Max(1, data.Length / 4096);
        for (int i = 0; i < data.Length; i += stride)
        {
            float a = MathF.Abs(data[i]);
            if (a > peak) peak = a;
        }

        float vScale = (rect.Height * 0.44f) / peak;
        int cols = Math.Max(2, (int)rect.Width);
        double samplesPerCol = (double)data.Length / cols;

        using SKPath path = new();
        bool started = false;

        for (int col = 0; col < cols; col++)
        {
            int i0 = (int)(col * samplesPerCol);
            int i1 = Math.Min(data.Length, (int)((col + 1) * samplesPerCol));
            if (i1 <= i0) i1 = Math.Min(data.Length, i0 + 1);

            float minV = float.MaxValue;
            float maxV = float.MinValue;
            for (int i = i0; i < i1; i++)
            {
                float s = data[i];
                if (s < minV) minV = s;
                if (s > maxV) maxV = s;
            }

            float x = rect.Left + col;
            float yMax = Math.Clamp(rect.MidY - maxV * vScale, rect.Top + 2f, rect.Bottom - 2f);
            float yMin = Math.Clamp(rect.MidY - minV * vScale, rect.Top + 2f, rect.Bottom - 2f);

            if (!started)
            {
                path.MoveTo(x, yMax);
                started = true;
            }
            else
            {
                path.LineTo(x, yMax);
            }

            if (MathF.Abs(yMin - yMax) > 0.5f)
            {
                path.LineTo(x, yMin);
            }
        }

        bool isLung = string.Equals(ModeName, "Lung", StringComparison.OrdinalIgnoreCase);
        bool isRaw = string.Equals(ModeName, "Raw", StringComparison.OrdinalIgnoreCase);
        using SKPaint tracePaint = new()
        {
            Color = isLung ? AccentGreen : (isRaw ? AccentNavy : AccentBlue),
            StrokeWidth = 1.4f * scale,
            Style = SKPaintStyle.Stroke,
            IsAntialias = true
        };
        canvas.DrawPath(path, tracePaint);

        // Draw Green playback playhead cursor
        double progress = Math.Clamp(PlaybackProgress, 0.0, 1.0);
        if (progress > 0.001)
        {
            float cursorX = rect.Left + (float)(progress * rect.Width);
            using SKPaint playedFill = new() { Color = AccentGreen.WithAlpha(24), Style = SKPaintStyle.Fill };
            canvas.DrawRect(new SKRect(rect.Left, rect.Top, cursorX, rect.Bottom), playedFill);

            using SKPaint cursorPaint = new() { Color = AccentGreen, StrokeWidth = 2f * scale, Style = SKPaintStyle.Stroke };
            canvas.DrawLine(cursorX, rect.Top, cursorX, rect.Bottom, cursorPaint);
        }
    }
}
