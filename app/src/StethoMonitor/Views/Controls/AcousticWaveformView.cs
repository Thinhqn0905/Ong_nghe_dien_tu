using System.Diagnostics;
using SkiaSharp;
using SkiaSharp.Views.Maui;
using SkiaSharp.Views.Maui.Controls;
using StethoMonitor.Core.Collections;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Views.Controls;

/// <summary>
/// 60 fps clinical waveform canvas on pure White (#FFFFFF) paper grid.
/// Renders Heart mode in Clinical Blue (#0284C7), Lung mode in Vital Green (#16A34A),
/// Raw mode in Deep Navy (#1E293B), and secondary Dual-sensor trace (ICS-40730) in contrasting Green/Teal.
/// </summary>
public sealed class AcousticWaveformView : SKCanvasView
{
    private static readonly SKColor BgWhite = SKColor.Parse("#FFFFFF");
    private static readonly SKColor GridMinor = SKColor.Parse("#F1F5F9");
    private static readonly SKColor GridMajor = SKColor.Parse("#E2E8F0");
    private static readonly SKColor CenterLine = SKColor.Parse("#CBD5E1");
    private static readonly SKColor TextDark = SKColor.Parse("#0F172A");
    private static readonly SKColor TextMuted = SKColor.Parse("#64748B");
    private static readonly SKColor AccentNavy = SKColor.Parse("#1E293B");
    private static readonly SKColor AccentBlue = SKColor.Parse("#0284C7");
    private static readonly SKColor AccentGreen = SKColor.Parse("#16A34A");
    private static readonly SKColor AccentTeal = SKColor.Parse("#0369A1");
    private static readonly SKColor BadgeBg = SKColor.Parse("#F8FAFC");
    private static readonly SKColor BadgeBorder = SKColor.Parse("#E2E8F0");

    public static readonly BindableProperty PrimaryBufferProperty = BindableProperty.Create(
        nameof(PrimaryBuffer), typeof(RingBuffer), typeof(AcousticWaveformView), null,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty SecondaryBufferProperty = BindableProperty.Create(
        nameof(SecondaryBuffer), typeof(RingBuffer), typeof(AcousticWaveformView), null,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty ModeProperty = BindableProperty.Create(
        nameof(Mode), typeof(AuscultationMode), typeof(AcousticWaveformView), AuscultationMode.Heart,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty SensorProperty = BindableProperty.Create(
        nameof(Sensor), typeof(SensorChannel), typeof(AcousticWaveformView), SensorChannel.Ics43434Digital,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty SampleRateHzProperty = BindableProperty.Create(
        nameof(SampleRateHz), typeof(int), typeof(AcousticWaveformView), 16000,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty DisplayGainProperty = BindableProperty.Create(
        nameof(DisplayGain), typeof(double), typeof(AcousticWaveformView), 2.0,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty WindowSecondsProperty = BindableProperty.Create(
        nameof(WindowSeconds), typeof(double), typeof(AcousticWaveformView), 3.0,
        propertyChanged: OnVisualPropertyChanged);

    public static readonly BindableProperty IsLiveProperty = BindableProperty.Create(
        nameof(IsLive), typeof(bool), typeof(AcousticWaveformView), false,
        propertyChanged: OnIsLiveChanged);

    private float[] _primaryScratch = new float[48000];
    private float[] _secondaryScratch = new float[48000];
    private float _smoothedPeak = 0.25f;
    private IDispatcherTimer? _renderTimer;
    private readonly Stopwatch _fpsWatch = Stopwatch.StartNew();
    private int _frameCounter;
    private double _currentFps;

    public AcousticWaveformView()
    {
        IgnorePixelScaling = false;
        Loaded += OnViewLoaded;
        Unloaded += OnViewUnloaded;
    }

    public RingBuffer? PrimaryBuffer
    {
        get => (RingBuffer?)GetValue(PrimaryBufferProperty);
        set => SetValue(PrimaryBufferProperty, value);
    }

    public RingBuffer? SecondaryBuffer
    {
        get => (RingBuffer?)GetValue(SecondaryBufferProperty);
        set => SetValue(SecondaryBufferProperty, value);
    }

    public AuscultationMode Mode
    {
        get => (AuscultationMode)GetValue(ModeProperty);
        set => SetValue(ModeProperty, value);
    }

    public SensorChannel Sensor
    {
        get => (SensorChannel)GetValue(SensorProperty);
        set => SetValue(SensorProperty, value);
    }

    public int SampleRateHz
    {
        get => (int)GetValue(SampleRateHzProperty);
        set => SetValue(SampleRateHzProperty, value);
    }

    public double DisplayGain
    {
        get => (double)GetValue(DisplayGainProperty);
        set => SetValue(DisplayGainProperty, value);
    }

    public double WindowSeconds
    {
        get => (double)GetValue(WindowSecondsProperty);
        set => SetValue(WindowSecondsProperty, value);
    }

    public bool IsLive
    {
        get => (bool)GetValue(IsLiveProperty);
        set => SetValue(IsLiveProperty, value);
    }

    private static void OnVisualPropertyChanged(BindableObject bindable, object oldValue, object newValue)
    {
        if (bindable is AcousticWaveformView view)
        {
            view.InvalidateSurface();
        }
    }

    private static void OnIsLiveChanged(BindableObject bindable, object oldValue, object newValue)
    {
        if (bindable is AcousticWaveformView view)
        {
            view.UpdateRenderTimer();
            view.InvalidateSurface();
        }
    }

    private void OnViewLoaded(object? sender, EventArgs e)
    {
        UpdateRenderTimer();
        InvalidateSurface();
    }

    private void OnViewUnloaded(object? sender, EventArgs e)
    {
        StopRenderTimer();
    }

    private void UpdateRenderTimer()
    {
        if (!IsLive)
        {
            StopRenderTimer();
            _currentFps = 0;
            return;
        }

        if (_renderTimer is null && Dispatcher is not null)
        {
            _renderTimer = Dispatcher.CreateTimer();
            _renderTimer.Interval = TimeSpan.FromMilliseconds(16); // ~60 fps
            _renderTimer.IsRepeating = true;
            _renderTimer.Tick += (_, _) => InvalidateSurface();
        }

        if (_renderTimer is not null && !_renderTimer.IsRunning)
        {
            _fpsWatch.Restart();
            _frameCounter = 0;
            _renderTimer.Start();
        }
    }

    private void StopRenderTimer()
    {
        if (_renderTimer is not null && _renderTimer.IsRunning)
        {
            _renderTimer.Stop();
        }
    }

    protected override void OnPaintSurface(SKPaintSurfaceEventArgs e)
    {
        base.OnPaintSurface(e);

        SKCanvas canvas = e.Surface.Canvas;
        int width = e.Info.Width;
        int height = e.Info.Height;
        canvas.Clear(BgWhite);

        if (width <= 16 || height <= 16)
        {
            return;
        }

        // Track actual FPS
        _frameCounter++;
        long elapsedMs = _fpsWatch.ElapsedMilliseconds;
        if (elapsedMs >= 500)
        {
            _currentFps = (_frameCounter * 1000.0) / elapsedMs;
            _frameCounter = 0;
            _fpsWatch.Restart();
        }

        float scale = width > 0 && Width > 0 ? (float)(width / Width) : 1f;
        scale = Math.Clamp(scale, 1f, 3f);

        float padLeft = 10f * scale;
        float padRight = 10f * scale;
        float padTop = 32f * scale;
        float padBottom = 22f * scale;

        SKRect plotRect = new(padLeft, padTop, width - padRight, height - padBottom);
        if (plotRect.Width <= 10 || plotRect.Height <= 10)
        {
            return;
        }

        DrawClinicalGrid(canvas, plotRect, scale);

        int fs = SampleRateHz > 0 ? SampleRateHz : 16000;
        double winSec = Math.Clamp(WindowSeconds, 1.0, 10.0);
        int windowSamples = Math.Max(256, (int)(fs * winSec));

        if (_primaryScratch.Length < windowSamples)
        {
            _primaryScratch = new float[windowSamples];
        }

        int primaryCount = PrimaryBuffer?.CopyLatest(_primaryScratch.AsSpan(0, windowSamples)) ?? 0;

        bool showDual = Sensor == SensorChannel.Dual && SecondaryBuffer is not null;
        int secondaryCount = 0;
        if (showDual)
        {
            if (_secondaryScratch.Length < windowSamples)
            {
                _secondaryScratch = new float[windowSamples];
            }

            secondaryCount = SecondaryBuffer!.CopyLatest(_secondaryScratch.AsSpan(0, windowSamples));
            showDual = secondaryCount > 1;
        }

        // Smooth auto-scale combined with user DisplayGain
        float framePeak = 0.05f;
        for (int i = 0; i < primaryCount; i += 4)
        {
            float abs = MathF.Abs(_primaryScratch[i]);
            if (abs > framePeak) framePeak = abs;
        }

        if (showDual)
        {
            for (int i = 0; i < secondaryCount; i += 4)
            {
                float abs = MathF.Abs(_secondaryScratch[i]);
                if (abs > framePeak) framePeak = abs;
            }
        }

        float alpha = framePeak > _smoothedPeak ? 0.25f : 0.04f;
        _smoothedPeak = _smoothedPeak + alpha * (Math.Clamp(framePeak, 0.05f, 1.0f) - _smoothedPeak);
        float effectiveGain = (float)Math.Clamp(DisplayGain, 0.25, 16.0);
        float verticalScale = (0.42f * plotRect.Height) / Math.Max(_smoothedPeak / effectiveGain, 0.04f);

        SKColor primaryColor = Mode switch
        {
            AuscultationMode.Heart => AccentBlue,
            AuscultationMode.Lung => AccentGreen,
            _ => AccentNavy
        };
        SKColor secondaryColor = Mode == AuscultationMode.Lung ? AccentTeal : AccentGreen;

        if (showDual)
        {
            // Draw ICS-40730 analog comparison trace in contrasting Green/Teal alongside primary
            DrawTrace(canvas, plotRect, _secondaryScratch.AsSpan(0, secondaryCount), windowSamples, verticalScale, secondaryColor.WithAlpha(210), 1.6f * scale);
        }

        if (primaryCount > 1)
        {
            DrawTrace(canvas, plotRect, _primaryScratch.AsSpan(0, primaryCount), windowSamples, verticalScale, primaryColor, 1.9f * scale);
        }
        else
        {
            DrawEmptyPrompt(canvas, plotRect, scale);
        }

        DrawOverlayHud(canvas, plotRect, scale, primaryColor, showDual, winSec, effectiveGain);
    }

    private void DrawClinicalGrid(SKCanvas canvas, SKRect rect, float scale)
    {
        using SKPaint minorPaint = new()
        {
            Color = GridMinor,
            StrokeWidth = 1f * scale,
            Style = SKPaintStyle.Stroke,
            IsAntialias = false
        };

        using SKPaint majorPaint = new()
        {
            Color = GridMajor,
            StrokeWidth = 1f * scale,
            Style = SKPaintStyle.Stroke,
            IsAntialias = false
        };

        using SKPaint zeroPaint = new()
        {
            Color = CenterLine,
            StrokeWidth = 1.2f * scale,
            Style = SKPaintStyle.Stroke,
            PathEffect = SKPathEffect.CreateDash([4f * scale, 4f * scale], 0)
        };

        int cols = 12;
        int rows = 8;

        for (int c = 0; c <= cols; c++)
        {
            float x = rect.Left + (rect.Width * c / cols);
            canvas.DrawLine(x, rect.Top, x, rect.Bottom, (c % 2 == 0) ? majorPaint : minorPaint);
        }

        for (int r = 0; r <= rows; r++)
        {
            float y = rect.Top + (rect.Height * r / rows);
            if (r == rows / 2)
            {
                canvas.DrawLine(rect.Left, y, rect.Right, y, zeroPaint);
            }
            else
            {
                canvas.DrawLine(rect.Left, y, rect.Right, y, (r % 2 == 0) ? majorPaint : minorPaint);
            }
        }

        // Crisp outer frame
        canvas.DrawRect(rect, majorPaint);
    }

    private static void DrawTrace(
        SKCanvas canvas,
        SKRect rect,
        ReadOnlySpan<float> samples,
        int windowSamples,
        float verticalScale,
        SKColor color,
        float strokeWidth)
    {
        int pixelCols = Math.Max(2, (int)rect.Width);
        float midY = rect.MidY;
        float topClamp = rect.Top + 2f;
        float bottomClamp = rect.Bottom - 2f;

        // Right-aligned live trace: newest sample at right edge
        float startRatio = 1f - ((float)samples.Length / windowSamples);
        float startX = rect.Left + Math.Max(0f, startRatio) * rect.Width;
        float drawWidth = rect.Right - startX;
        int activeCols = Math.Max(2, (int)drawWidth);

        using SKPath path = new();
        bool started = false;

        if (samples.Length <= activeCols * 2)
        {
            float stepX = drawWidth / Math.Max(1, samples.Length - 1);
            for (int i = 0; i < samples.Length; i++)
            {
                float x = startX + (i * stepX);
                float y = Math.Clamp(midY - (samples[i] * verticalScale), topClamp, bottomClamp);
                if (!started)
                {
                    path.MoveTo(x, y);
                    started = true;
                }
                else
                {
                    path.LineTo(x, y);
                }
            }
        }
        else
        {
            // Min/max envelope per horizontal pixel column for sharp, zero-aliasing PCG transients
            double samplesPerCol = (double)samples.Length / activeCols;
            for (int col = 0; col < activeCols; col++)
            {
                int i0 = (int)(col * samplesPerCol);
                int i1 = Math.Min(samples.Length, (int)((col + 1) * samplesPerCol));
                if (i1 <= i0) i1 = Math.Min(samples.Length, i0 + 1);

                float minVal = float.MaxValue;
                float maxVal = float.MinValue;
                for (int i = i0; i < i1; i++)
                {
                    float s = samples[i];
                    if (s < minVal) minVal = s;
                    if (s > maxVal) maxVal = s;
                }

                float x = startX + col;
                float yMax = Math.Clamp(midY - (maxVal * verticalScale), topClamp, bottomClamp);
                float yMin = Math.Clamp(midY - (minVal * verticalScale), topClamp, bottomClamp);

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
        }

        using SKPaint tracePaint = new()
        {
            Color = color,
            StrokeWidth = strokeWidth,
            Style = SKPaintStyle.Stroke,
            StrokeJoin = SKStrokeJoin.Round,
            StrokeCap = SKStrokeCap.Round,
            IsAntialias = true
        };

        canvas.DrawPath(path, tracePaint);
    }

    private static void DrawEmptyPrompt(SKCanvas canvas, SKRect rect, float scale)
    {
        using SKFont font = new() { Size = 12f * scale };
        using SKPaint textPaint = new()
        {
            Color = TextMuted,
            IsAntialias = true
        };

        canvas.DrawText(
            "Nhấn Kết nối để thu sóng âm thanh thời gian thực (PCG / Phổi)",
            rect.MidX,
            rect.MidY - 6f * scale,
            SKTextAlign.Center,
            font,
            textPaint);
    }

    private void DrawOverlayHud(
        SKCanvas canvas,
        SKRect plotRect,
        float scale,
        SKColor primaryColor,
        bool showDual,
        double winSec,
        float gain)
    {
        using SKPaint dotPaint = new() { Style = SKPaintStyle.Fill, IsAntialias = true };
        using SKFont labelFont = new() { Size = 11f * scale, Embolden = true };
        using SKPaint labelPaint = new()
        {
            Color = TextDark,
            IsAntialias = true
        };
        using SKFont mutedFont = new() { Size = 10.5f * scale };
        using SKPaint mutedPaint = new()
        {
            Color = TextMuted,
            IsAntialias = true
        };

        float topY = 18f * scale;
        float cursorX = plotRect.Left;

        bool isCompact = plotRect.Width < 520f * scale;

        // Primary sensor dot & legend
        string primaryLabel = Sensor switch
        {
            SensorChannel.Ics40730Analog => isCompact ? "ICS-40730" : "ICS-40730 (Analog)",
            SensorChannel.Inmp441Legacy => isCompact ? "INMP441" : "INMP441 (Legacy)",
            SensorChannel.Dual => isCompact ? "ICS-43434" : "ICS-43434 (Digital)",
            _ => isCompact ? "ICS-43434" : "ICS-43434 (Digital)"
        };

        dotPaint.Color = primaryColor;
        canvas.DrawCircle(cursorX + 5f * scale, topY - 4f * scale, 4f * scale, dotPaint);
        cursorX += 13f * scale;
        canvas.DrawText(primaryLabel, cursorX, topY, SKTextAlign.Left, labelFont, labelPaint);
        cursorX += labelFont.MeasureText(primaryLabel) + (isCompact ? 8f : 14f) * scale;

        if (showDual)
        {
            dotPaint.Color = AccentGreen;
            canvas.DrawCircle(cursorX + 5f * scale, topY - 4f * scale, 4f * scale, dotPaint);
            cursorX += 13f * scale;
            string secondaryLabel = isCompact ? "ICS-40730" : "ICS-40730 (Analog)";
            canvas.DrawText(secondaryLabel, cursorX, topY, SKTextAlign.Left, labelFont, labelPaint);
        }

        // Right HUD pill: Mode | Gain | FPS
        string modeText = Mode switch
        {
            AuscultationMode.Heart => isCompact ? "TIM" : "TIM 20–500 Hz",
            AuscultationMode.Lung => isCompact ? "PHỔI" : "PHỔI 50–2000 Hz",
            _ => "RAW"
        };
        string rightText = isCompact
            ? $"{modeText} | x{gain:F1}"
            : $"{modeText}  |  x{gain:F1}  |  {(IsLive ? $"{_currentFps:F0} FPS" : "IDLE")}";
        float rightWidth = mutedFont.MeasureText(rightText);
        SKRect pillRect = new(
            plotRect.Right - rightWidth - 14f * scale,
            topY - 14f * scale,
            plotRect.Right,
            topY + 4f * scale);

        using SKPaint pillFill = new() { Color = BadgeBg, Style = SKPaintStyle.Fill, IsAntialias = true };
        using SKPaint pillStroke = new() { Color = BadgeBorder, Style = SKPaintStyle.Stroke, StrokeWidth = 1f * scale, IsAntialias = true };
        canvas.DrawRoundRect(pillRect, 6f * scale, 6f * scale, pillFill);
        canvas.DrawRoundRect(pillRect, 6f * scale, 6f * scale, pillStroke);
        canvas.DrawText(rightText, pillRect.Left + 7f * scale, topY - 1f * scale, SKTextAlign.Left, mutedFont, mutedPaint);

        // Bottom time axis ticks
        float axisY = plotRect.Bottom + 14f * scale;
        canvas.DrawText($"-{winSec:F1} s", plotRect.Left, axisY, SKTextAlign.Left, mutedFont, mutedPaint);
        canvas.DrawText($"-{winSec * 0.5:F1} s", plotRect.MidX, axisY, SKTextAlign.Center, mutedFont, mutedPaint);
        canvas.DrawText("0.0 s (Hiện tại)", plotRect.Right, axisY, SKTextAlign.Right, mutedFont, mutedPaint);
    }
}
