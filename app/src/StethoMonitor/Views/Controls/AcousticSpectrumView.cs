using SkiaSharp;
using SkiaSharp.Views.Maui;
using SkiaSharp.Views.Maui.Controls;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Views.Controls;

/// <summary>
/// Clinical logarithmic FFT spectrum view (20 Hz to 2000 Hz) on pure White (#FFFFFF).
/// Highlights the critical 20-60 Hz sub-low band (ICS-43434 roll-off zone) in soft Slate (#14475569),
/// fills the spectrum area in soft Blue (#220284C7) with crisp Blue (#0284C7) stroke,
/// and marks the dominant peak frequency in Vital Green (#16A34A).
/// </summary>
public sealed class AcousticSpectrumView : SKCanvasView
{
    private const double MinFreqHz = 20.0;
    private const double MaxFreqHz = 2000.0;
    private const double MinDb = -100.0;
    private const double MaxDb = 0.0;

    private static readonly double[] FreqTicks = [20, 30, 50, 60, 100, 200, 300, 500, 1000, 2000];
    private static readonly double[] DbTicks = [-100, -80, -60, -40, -20, 0];

    private static readonly SKColor BgWhite = SKColor.Parse("#FFFFFF");
    private static readonly SKColor GridMajor = SKColor.Parse("#E2E8F0");
    private static readonly SKColor GridMinor = SKColor.Parse("#F1F5F9");
    private static readonly SKColor TextDark = SKColor.Parse("#0F172A");
    private static readonly SKColor TextMuted = SKColor.Parse("#64748B");

    private static readonly SKColor SubLowTint = SKColor.Parse("#14475569");
    private static readonly SKColor AccentSlate = SKColor.Parse("#475569");
    private static readonly SKColor SpectrumFill = SKColor.Parse("#220284C7");
    private static readonly SKColor AccentBlue = SKColor.Parse("#0284C7");
    private static readonly SKColor AccentGreen = SKColor.Parse("#16A34A");
    private static readonly SKColor AccentGreenSoft = SKColor.Parse("#F0FDF4");

    public static readonly BindableProperty SnapshotProperty = BindableProperty.Create(
        nameof(Snapshot), typeof(SpectrumSnapshot), typeof(AcousticSpectrumView), null,
        propertyChanged: (bindable, _, _) => ((AcousticSpectrumView)bindable).InvalidateSurface());

    public AcousticSpectrumView()
    {
        IgnorePixelScaling = false;
    }

    public SpectrumSnapshot? Snapshot
    {
        get => (SpectrumSnapshot?)GetValue(SnapshotProperty);
        set => SetValue(SnapshotProperty, value);
    }

    protected override void OnPaintSurface(SKPaintSurfaceEventArgs e)
    {
        base.OnPaintSurface(e);

        SKCanvas canvas = e.Surface.Canvas;
        int width = e.Info.Width;
        int height = e.Info.Height;
        canvas.Clear(BgWhite);

        if (width <= 40 || height <= 40)
        {
            return;
        }

        float scale = width > 0 && Width > 0 ? (float)(width / Width) : 1f;
        scale = Math.Clamp(scale, 1f, 3f);

        float padLeft = 46f * scale;
        float padRight = 14f * scale;
        float padTop = 26f * scale;
        float padBottom = 26f * scale;

        SKRect plotRect = new(padLeft, padTop, width - padRight, height - padBottom);
        if (plotRect.Width <= 20 || plotRect.Height <= 20)
        {
            return;
        }

        DrawSubLowHighlight(canvas, plotRect, scale);
        DrawLogGrid(canvas, plotRect, scale);

        SpectrumSnapshot? snap = Snapshot;
        if (snap is not null && snap.FrequenciesHz.Length > 2 && snap.MagnitudesDb.Length == snap.FrequenciesHz.Length)
        {
            DrawSpectrumCurve(canvas, plotRect, snap, scale);
            DrawPeakMarker(canvas, plotRect, snap, scale);
        }
        else
        {
            using SKFont emptyFont = new() { Size = 12f * scale };
            using SKPaint emptyPaint = new()
            {
                Color = TextMuted,
                IsAntialias = true
            };
            canvas.DrawText("Đang chờ dữ liệu phổ FFT (20–2000 Hz)...", plotRect.MidX, plotRect.MidY, SKTextAlign.Center, emptyFont, emptyPaint);
        }

        DrawHeaderLegend(canvas, plotRect, scale);
    }

    private static float FreqToX(double freqHz, SKRect rect)
    {
        double clamped = Math.Clamp(freqHz, MinFreqHz, MaxFreqHz);
        double ratio = (Math.Log10(clamped) - Math.Log10(MinFreqHz)) / (Math.Log10(MaxFreqHz) - Math.Log10(MinFreqHz));
        return rect.Left + (float)(ratio * rect.Width);
    }

    private static float DbToY(double db, SKRect rect)
    {
        double clamped = Math.Clamp(db, MinDb, MaxDb);
        double ratio = (MaxDb - clamped) / (MaxDb - MinDb);
        return rect.Top + (float)(ratio * rect.Height);
    }

    private static void DrawSubLowHighlight(SKCanvas canvas, SKRect rect, float scale)
    {
        float x20 = FreqToX(20.0, rect);
        float x60 = FreqToX(60.0, rect);
        float x500 = FreqToX(500.0, rect);

        SKRect subLowRect = new(x20, rect.Top, x60, rect.Bottom);
        using SKPaint subLowPaint = new() { Color = SubLowTint, Style = SKPaintStyle.Fill };
        canvas.DrawRect(subLowRect, subLowPaint);

        // Band boundary lines at 60 Hz (Slate) and 500 Hz (Blue)
        using SKPaint boundary60 = new()
        {
            Color = AccentSlate.WithAlpha(150),
            StrokeWidth = 1.2f * scale,
            Style = SKPaintStyle.Stroke,
            PathEffect = SKPathEffect.CreateDash([4f * scale, 4f * scale], 0)
        };
        canvas.DrawLine(x60, rect.Top, x60, rect.Bottom, boundary60);

        using SKPaint boundary500 = new()
        {
            Color = AccentBlue.WithAlpha(120),
            StrokeWidth = 1.1f * scale,
            Style = SKPaintStyle.Stroke,
            PathEffect = SKPathEffect.CreateDash([4f * scale, 4f * scale], 0)
        };
        canvas.DrawLine(x500, rect.Top, x500, rect.Bottom, boundary500);

        // Band zone labels inside top of plot
        using SKFont zoneBoldFont = new() { Size = 9.5f * scale, Embolden = true };
        using SKFont zoneRegFont = new() { Size = 9.5f * scale };

        using SKPaint slateLabel = new() { Color = AccentSlate, IsAntialias = true };
        canvas.DrawText("20–60 Hz", (x20 + x60) * 0.5f, rect.Top + 13f * scale, SKTextAlign.Center, zoneBoldFont, slateLabel);
        canvas.DrawText("Roll-off", (x20 + x60) * 0.5f, rect.Top + 24f * scale, SKTextAlign.Center, zoneRegFont, slateLabel);

        using SKPaint blueLabel = new() { Color = AccentBlue, IsAntialias = true };
        canvas.DrawText("60–500 Hz (Tim)", (x60 + x500) * 0.5f, rect.Top + 13f * scale, SKTextAlign.Center, zoneBoldFont, blueLabel);

        using SKPaint greenLabel = new() { Color = AccentGreen, IsAntialias = true };
        canvas.DrawText("500–2000 Hz (Phổi)", (x500 + rect.Right) * 0.5f, rect.Top + 13f * scale, SKTextAlign.Center, zoneBoldFont, greenLabel);
    }

    private static void DrawLogGrid(SKCanvas canvas, SKRect rect, float scale)
    {
        using SKPaint gridMajor = new() { Color = GridMajor, StrokeWidth = 1f * scale, Style = SKPaintStyle.Stroke };
        using SKPaint gridMinor = new() { Color = GridMinor, StrokeWidth = 1f * scale, Style = SKPaintStyle.Stroke };
        using SKFont tickFont = new() { Size = 10f * scale };
        using SKPaint tickLabel = new()
        {
            Color = TextMuted,
            IsAntialias = true
        };

        // Vertical log-frequency gridlines
        foreach (double f in FreqTicks)
        {
            float x = FreqToX(f, rect);
            bool isMajor = f is 20 or 60 or 100 or 500 or 1000 or 2000;
            canvas.DrawLine(x, rect.Top, x, rect.Bottom, isMajor ? gridMajor : gridMinor);

            if (isMajor || f is 30 or 200)
            {
                string label = f >= 1000 ? $"{f / 1000:0}k" : $"{f:0}";
                canvas.DrawText(label, x, rect.Bottom + 15f * scale, SKTextAlign.Center, tickFont, tickLabel);
            }
        }

        // Horizontal dBFS gridlines
        foreach (double db in DbTicks)
        {
            float y = DbToY(db, rect);
            canvas.DrawLine(rect.Left, y, rect.Right, y, gridMajor);
            canvas.DrawText($"{db:0}", rect.Left - 6f * scale, y + 3.5f * scale, SKTextAlign.Right, tickFont, tickLabel);
        }

        // Outer border
        canvas.DrawRect(rect, gridMajor);
    }

    private static void DrawSpectrumCurve(SKCanvas canvas, SKRect rect, SpectrumSnapshot snap, float scale)
    {
        double[] freqs = snap.FrequenciesHz;
        double[] mags = snap.MagnitudesDb;

        using SKPath linePath = new();
        using SKPath fillPath = new();

        bool started = false;
        float firstX = rect.Left;
        float lastX = rect.Left;

        for (int i = 1; i < freqs.Length; i++)
        {
            double f = freqs[i];
            if (f < MinFreqHz) continue;
            if (f > MaxFreqHz) break;

            float x = FreqToX(f, rect);
            float y = DbToY(mags[i], rect);

            if (!started)
            {
                firstX = x;
                linePath.MoveTo(x, y);
                fillPath.MoveTo(x, rect.Bottom);
                fillPath.LineTo(x, y);
                started = true;
            }
            else
            {
                linePath.LineTo(x, y);
                fillPath.LineTo(x, y);
            }

            lastX = x;
        }

        if (!started)
        {
            return;
        }

        fillPath.LineTo(lastX, rect.Bottom);
        fillPath.Close();

        using SKPaint fillPaint = new()
        {
            Color = SpectrumFill,
            Style = SKPaintStyle.Fill,
            IsAntialias = true
        };
        canvas.DrawPath(fillPath, fillPaint);

        using SKPaint strokePaint = new()
        {
            Color = AccentBlue,
            StrokeWidth = 2f * scale,
            Style = SKPaintStyle.Stroke,
            StrokeJoin = SKStrokeJoin.Round,
            IsAntialias = true
        };
        canvas.DrawPath(linePath, strokePaint);
    }

    private static void DrawPeakMarker(SKCanvas canvas, SKRect rect, SpectrumSnapshot snap, float scale)
    {
        double peakHz = snap.PeakFrequencyHz;
        if (peakHz < MinFreqHz || peakHz > MaxFreqHz)
        {
            return;
        }

        // Find nearest bin magnitude for peak dot Y
        double peakDb = MinDb;
        double bestDist = double.MaxValue;
        for (int i = 1; i < snap.FrequenciesHz.Length; i++)
        {
            double dist = Math.Abs(snap.FrequenciesHz[i] - peakHz);
            if (dist < bestDist)
            {
                bestDist = dist;
                peakDb = snap.MagnitudesDb[i];
            }
        }

        float px = FreqToX(peakHz, rect);
        float py = DbToY(peakDb, rect);

        using SKPaint vLinePaint = new()
        {
            Color = AccentGreen.WithAlpha(180),
            StrokeWidth = 1.3f * scale,
            Style = SKPaintStyle.Stroke,
            PathEffect = SKPathEffect.CreateDash([3f * scale, 3f * scale], 0)
        };
        canvas.DrawLine(px, rect.Top, px, rect.Bottom, vLinePaint);

        using SKPaint dotPaint = new()
        {
            Color = AccentGreen,
            Style = SKPaintStyle.Fill,
            IsAntialias = true
        };
        using SKPaint haloPaint = new()
        {
            Color = BgWhite,
            Style = SKPaintStyle.Stroke,
            StrokeWidth = 2f * scale,
            IsAntialias = true
        };
        canvas.DrawCircle(px, py, 4.5f * scale, dotPaint);
        canvas.DrawCircle(px, py, 4.5f * scale, haloPaint);

        // Callout badge
        string text = $"Đỉnh {peakHz:F1} Hz ({peakDb:F1} dB)";
        using SKFont badgeFont = new() { Size = 10.5f * scale, Embolden = true };
        using SKPaint textPaint = new()
        {
            Color = AccentGreen,
            IsAntialias = true
        };

        float textW = badgeFont.MeasureText(text);
        float badgeW = textW + 12f * scale;
        float badgeH = 18f * scale;
        float bx = Math.Clamp(px + 6f * scale, rect.Left + 4f * scale, rect.Right - badgeW - 4f * scale);
        float by = Math.Clamp(py - badgeH - 4f * scale, rect.Top + 28f * scale, rect.Bottom - badgeH - 4f * scale);

        SKRect badgeRect = new(bx, by, bx + badgeW, by + badgeH);
        using SKPaint badgeFill = new() { Color = AccentGreenSoft, Style = SKPaintStyle.Fill, IsAntialias = true };
        using SKPaint badgeStroke = new() { Color = AccentGreen, Style = SKPaintStyle.Stroke, StrokeWidth = 1f * scale, IsAntialias = true };
        canvas.DrawRoundRect(badgeRect, 5f * scale, 5f * scale, badgeFill);
        canvas.DrawRoundRect(badgeRect, 5f * scale, 5f * scale, badgeStroke);
        canvas.DrawText(text, bx + 6f * scale, by + 13f * scale, SKTextAlign.Left, badgeFont, textPaint);
    }

    private static void DrawHeaderLegend(SKCanvas canvas, SKRect rect, float scale)
    {
        using SKFont titleFont = new() { Size = 11f * scale, Embolden = true };
        using SKPaint titlePaint = new()
        {
            Color = TextDark,
            IsAntialias = true
        };
        canvas.DrawText("Phổ tần số FFT (dBFS vs Hz - Log)", rect.Left, 16f * scale, SKTextAlign.Left, titleFont, titlePaint);

        using SKFont axisFont = new() { Size = 10f * scale };
        using SKPaint axisPaint = new()
        {
            Color = TextMuted,
            IsAntialias = true
        };
        canvas.DrawText("dBFS", rect.Left - 6f * scale, 16f * scale, SKTextAlign.Right, axisFont, axisPaint);
    }
}
