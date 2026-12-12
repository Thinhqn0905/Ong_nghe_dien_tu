using System.Diagnostics;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Services.Transport;

/// <summary>
/// Real-time simulated acoustic auscultation transport (16 kHz / 8 kHz, 32 ms frames).
/// Synthesizes realistic S1/S2 heart sounds (~72 BPM), vesicular breathing (~16 breaths/min),
/// and distinct ICS-43434 (digital) vs ICS-40730 (analog bass-rich) responses in Dual mode.
/// </summary>
public sealed class SimulatedStethoTransport : IStethoTransport
{
  private const int FrameDurationMs = 32;
  private const double BaseHeartRateBpm = 72.0;
  private const double BreathPeriodSeconds = 3.75; // 16 breaths/min
  private const double TwoPi = Math.PI * 2.0;

  private CancellationTokenSource? _cts;
  private Task? _loopTask;

  private volatile bool _isConnected;
  private volatile int _modeValue = (int)AuscultationMode.Heart;
  private volatile int _gainDb;
  private int _sampleRateHz = 16000;
  private SensorChannel _channel = SensorChannel.Ics43434Digital;

  private uint _sequence;
  private uint _sampleIndex;
  private uint _clipCount;

  // Deterministic PRNG for ambient + vesicular airflow noise
  private uint _rngState = 0x57E70001u;

  // Two cascaded biquad resonators for 150-900 Hz vesicular breath shaping
  private BiquadState _lungBpLow;
  private BiquadState _lungBpHigh;

  // Sensor character filters: digital 60 Hz HPF vs analog 18 Hz HPF + sub-60 Hz bass warmth
  private float _hpf60PrevX;
  private float _hpf60PrevY;
  private float _hpf18PrevX;
  private float _hpf18PrevY;
  private float _bassLpY;

  public string Name => "Simulated Stethoscope";
  public bool IsConnected => _isConnected;

  public event EventHandler<AudioFrame>? FrameReceived;
  public event EventHandler<DeviceStatus>? StatusReceived;
  public event EventHandler<bool>? ConnectionStateChanged;
  public event EventHandler<string>? DiagnosticLog;

  public Task StartAsync(
    AuscultationMode mode,
    int sampleRateHz,
    SensorChannel sensor,
    CancellationToken ct = default)
  {
    if (_isConnected)
    {
      return Task.CompletedTask;
    }

    _modeValue = (int)mode;
    _sampleRateHz = sampleRateHz == 8000 ? 8000 : 16000;
    _channel = sensor;
    _sequence = 0;
    _sampleIndex = 0;
    _clipCount = 0;

    ResetFilterStates(_sampleRateHz);

    _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
    _isConnected = true;
    ConnectionStateChanged?.Invoke(this, true);
    DiagnosticLog?.Invoke(
      this,
      $"[SIM] Started real-time acoustic generator (mode={mode}, fs={_sampleRateHz} Hz, sensor={sensor}).");

    _loopTask = Task.Run(() => RunGeneratorLoopAsync(_cts.Token), CancellationToken.None);
    return Task.CompletedTask;
  }

  public async Task StopAsync()
  {
    if (!_isConnected && _loopTask is null)
    {
      return;
    }

    if (_cts is not null)
    {
      try { _cts.Cancel(); } catch { }
    }

    if (_loopTask is not null)
    {
      try
      {
        await _loopTask.ConfigureAwait(false);
      }
      catch (OperationCanceledException)
      {
      }
      _loopTask = null;
    }

    _cts?.Dispose();
    _cts = null;

    if (_isConnected)
    {
      _isConnected = false;
      ConnectionStateChanged?.Invoke(this, false);
      DiagnosticLog?.Invoke(this, "[SIM] Stopped acoustic generator.");
    }
  }

  public Task SendModeAsync(AuscultationMode mode, CancellationToken ct = default)
  {
    _modeValue = (int)mode;
    DiagnosticLog?.Invoke(this, $"[SIM] Switched auscultation mode to {mode}.");
    return Task.CompletedTask;
  }

  public Task SendGainAsync(sbyte gainDb, CancellationToken ct = default)
  {
    int clamped = Math.Clamp((int)gainDb, -12, 24);
    _gainDb = clamped;
    DiagnosticLog?.Invoke(this, $"[SIM] Set digital gain to {clamped} dB.");
    return Task.CompletedTask;
  }

  public async ValueTask DisposeAsync()
  {
    await StopAsync().ConfigureAwait(false);
  }

  private async Task RunGeneratorLoopAsync(CancellationToken token)
  {
    int fs = _sampleRateHz;
    int samplesPerFrame = (fs * FrameDurationMs) / 1000; // 512 @ 16 kHz, 256 @ 8 kHz
    double dt = 1.0 / fs;

    // 1st-order HPF RC coefficients
    float alpha60 = (float)(1.0 / (1.0 + TwoPi * 60.0 / fs));
    float alpha18 = (float)(1.0 / (1.0 + TwoPi * 18.0 / fs));
    float alphaBassLp = (float)(TwoPi * 55.0 / (TwoPi * 55.0 + fs));

    double simTime = 0.0;
    double beatStartTime = 0.0;
    double currentBeatPeriod = 60.0 / BaseHeartRateBpm;

    Stopwatch statusWatch = Stopwatch.StartNew();
    EmitStatus();

    using PeriodicTimer timer = new(TimeSpan.FromMilliseconds(FrameDurationMs));
    try
    {
      while (await timer.WaitForNextTickAsync(token).ConfigureAwait(false))
      {
        AuscultationMode mode = (AuscultationMode)_modeValue;
        float gainLinear = MathF.Pow(10f, _gainDb / 20f);
        bool isDual = _channel == SensorChannel.Dual;

        float[] primary = new float[samplesPerFrame];
        float[]? secondary = isDual ? new float[samplesPerFrame] : null;

        GetModeWeights(mode, out double heartWeight, out double lungWeight, out double subBassWeight);

        for (int i = 0; i < samplesPerFrame; i++)
        {
          // Advance beat boundary with subtle respiratory sinus arrhythmia (~72 BPM +/- 2 BPM)
          double beatElapsed = simTime - beatStartTime;
          if (beatElapsed >= currentBeatPeriod)
          {
            beatStartTime += currentBeatPeriod;
            beatElapsed = simTime - beatStartTime;
            double rsaMod = 1.0 + 0.025 * Math.Sin(TwoPi * simTime / BreathPeriodSeconds);
            currentBeatPeriod = (60.0 / BaseHeartRateBpm) * rsaMod;
          }

          // 1. Heart sound synthesis: S1 (45 Hz + 110 Hz) and S2 (65 Hz + 160 Hz, +280 ms)
          double heart = SynthesizeHeartSample(beatElapsed);

          // 2. Lung vesicular breathing synthesis (~16 breaths/min, 150-900 Hz band-shaped airflow)
          double lung = SynthesizeLungSample(simTime);

          // 3. Subtle low-frequency chest-wall / apex impulse rumble (24-42 Hz)
          double subBass = 0.08 * Math.Sin(TwoPi * 28.0 * beatElapsed) * Math.Exp(-beatElapsed * 6.5)
                         + 0.03 * Math.Sin(TwoPi * 36.0 * simTime);

          // 4. Ambient sensor noise
          double ambient = NextGaussianApprox() * 0.0045;

          float rawAcoustic = (float)(heartWeight * heart + lungWeight * lung + subBassWeight * subBass + ambient);

          // Digital MEMS path (ICS-43434): 60 Hz HPF character
          float digitalSample = alpha60 * (_hpf60PrevY + rawAcoustic - _hpf60PrevX);
          _hpf60PrevX = rawAcoustic;
          _hpf60PrevY = digitalSample;

          // Analog MEMS path (ICS-40730 / PCM1808): 18 Hz HPF + fuller 20-60 Hz bass response
          float analogHpf = alpha18 * (_hpf18PrevY + rawAcoustic - _hpf18PrevX);
          _hpf18PrevX = rawAcoustic;
          _hpf18PrevY = analogHpf;
          _bassLpY += alphaBassLp * (analogHpf - _bassLpY);
          float analogSample = analogHpf + 0.45f * _bassLpY;

          float outPrimary = _channel switch
          {
            SensorChannel.Ics40730Analog => analogSample,
            SensorChannel.Inmp441Legacy => digitalSample + (float)(NextGaussianApprox() * 0.004),
            _ => digitalSample
          };

          outPrimary = ApplyGainAndClip(outPrimary, gainLinear);
          primary[i] = outPrimary;

          if (secondary is not null)
          {
            secondary[i] = ApplyGainAndClip(analogSample, gainLinear);
          }

          simTime += dt;
        }

        uint seq = _sequence++;
        uint startSampleIndex = _sampleIndex;
        _sampleIndex += (uint)samplesPerFrame;

        AudioFrame frame = new(
          TimestampMs: DateTimeOffset.UtcNow.ToUnixTimeMilliseconds(),
          Sequence: seq,
          SampleIndex: startSampleIndex,
          SampleRateHz: fs,
          Samples: primary,
          Channel: _channel,
          SecondarySamples: secondary);

        FrameReceived?.Invoke(this, frame);

        if (statusWatch.ElapsedMilliseconds >= 1000)
        {
          statusWatch.Restart();
          EmitStatus();
        }
      }
    }
    catch (OperationCanceledException)
    {
    }
  }

  private void EmitStatus()
  {
    string sensorName = _channel switch
    {
      SensorChannel.Ics40730Analog => "PCM1808",
      SensorChannel.Dual => "DUAL",
      SensorChannel.Inmp441Legacy => "INMP441",
      _ => "ICS43434"
    };

    int vbatJitter = (int)((NextUInt() % 7) - 3);
    DeviceStatus status = new(
      Sensor: sensorName,
      Mode: (AuscultationMode)_modeValue,
      SampleRateHz: _sampleRateHz,
      Encoding: "pcm16",
      VbatMv: 4230 + vbatJitter,
      VbatState: "NORMAL",
      Sequence: _sequence,
      Drops: 0,
      ClipCount: _clipCount,
      Mtu: 247);

    StatusReceived?.Invoke(this, status);
  }

  private static void GetModeWeights(
    AuscultationMode mode,
    out double heartWeight,
    out double lungWeight,
    out double subBassWeight)
  {
    switch (mode)
    {
      case AuscultationMode.Heart:
        heartWeight = 1.00;
        lungWeight = 0.12;
        subBassWeight = 0.25;
        break;
      case AuscultationMode.Lung:
        heartWeight = 0.22;
        lungWeight = 1.00;
        subBassWeight = 0.12;
        break;
      default: // Raw
        heartWeight = 0.85;
        lungWeight = 0.55;
        subBassWeight = 0.35;
        break;
    }
  }

  private static double SynthesizeHeartSample(double beatElapsed)
  {
    double sample = 0.0;

    // S1 ("lub"): ~45 Hz fundamental + ~110 Hz mitral/tricuspid closure harmonic
    if (beatElapsed >= 0.0 && beatElapsed < 0.14)
    {
      double env1 = beatElapsed < 0.020
        ? Math.Sin((Math.PI * 0.5) * (beatElapsed / 0.020))
        : Math.Exp(-(beatElapsed - 0.020) / 0.028);

      sample += env1 * (
        0.48 * Math.Sin(TwoPi * 45.0 * beatElapsed)
        + 0.26 * Math.Sin(TwoPi * 110.0 * beatElapsed + 0.4)
        + 0.14 * Math.Sin(TwoPi * 30.0 * beatElapsed));
    }

    // S2 ("dub"): 280 ms after S1, ~65 Hz + ~160 Hz aortic/pulmonic closure
    double t2 = beatElapsed - 0.280;
    if (t2 >= 0.0 && t2 < 0.10)
    {
      double env2 = t2 < 0.012
        ? Math.Sin((Math.PI * 0.5) * (t2 / 0.012))
        : Math.Exp(-(t2 - 0.012) / 0.019);

      sample += env2 * (
        0.38 * Math.Sin(TwoPi * 65.0 * t2)
        + 0.24 * Math.Sin(TwoPi * 160.0 * t2 + 0.7));
    }

    return sample;
  }

  private double SynthesizeLungSample(double simTime)
  {
    double phase = simTime % BreathPeriodSeconds;
    double envelope;

    if (phase < 1.55)
    {
      // Inspiration: smooth rise and gentle taper (dominant vesicular phase)
      double u = phase / 1.55;
      envelope = Math.Sin(Math.PI * u);
      envelope = 0.06 + 0.94 * envelope * Math.Sqrt(envelope);
    }
    else if (phase < 3.30)
    {
      // Expiration: softer amplitude with exponential decay
      double u = (phase - 1.55) / 1.75;
      envelope = 0.05 + 0.46 * Math.Sin(Math.PI * u) * Math.Exp(-1.1 * u);
    }
    else
    {
      // End-expiratory pause
      envelope = 0.04;
    }

    double white = NextGaussianApprox();
    double lowBand = _lungBpLow.Process(white);
    double highBand = _lungBpHigh.Process(white);

    // Combine 260 Hz and 620 Hz bands for authentic 150-900 Hz vesicular breath texture
    return envelope * (0.30 * lowBand + 0.16 * highBand);
  }

  private float ApplyGainAndClip(float sample, float gainLinear)
  {
    float scaled = sample * gainLinear;
    if (scaled >= 0.999f)
    {
      _clipCount++;
      return 0.999f;
    }

    if (scaled <= -0.999f)
    {
      _clipCount++;
      return -0.999f;
    }

    return scaled;
  }

  private void ResetFilterStates(int sampleRateHz)
  {
    _hpf60PrevX = 0f;
    _hpf60PrevY = 0f;
    _hpf18PrevX = 0f;
    _hpf18PrevY = 0f;
    _bassLpY = 0f;

    _lungBpLow = BiquadState.CreateBandpass(sampleRateHz, centerHz: 260.0, q: 1.05);
    _lungBpHigh = BiquadState.CreateBandpass(sampleRateHz, centerHz: 620.0, q: 1.35);
  }

  private uint NextUInt()
  {
    uint x = _rngState;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    _rngState = x;
    return x;
  }

  private double NextGaussianApprox()
  {
    // Sum of 3 uniforms approximates zero-mean unit-variance Gaussian cheaply
    const double invMax = 1.0 / uint.MaxValue;
    double sum = (NextUInt() * invMax) + (NextUInt() * invMax) + (NextUInt() * invMax);
    return (sum - 1.5) * 2.0;
  }

  private struct BiquadState
  {
    private readonly double _b0, _b1, _b2, _a1, _a2;
    private double _z1, _z2;

    private BiquadState(double b0, double b1, double b2, double a1, double a2)
    {
      _b0 = b0;
      _b1 = b1;
      _b2 = b2;
      _a1 = a1;
      _a2 = a2;
      _z1 = 0;
      _z2 = 0;
    }

    public static BiquadState CreateBandpass(int fs, double centerHz, double q)
    {
      double omega = TwoPi * centerHz / fs;
      double sinW = Math.Sin(omega);
      double cosW = Math.Cos(omega);
      double alpha = sinW / (2.0 * q);

      double b0 = alpha;
      double b1 = 0.0;
      double b2 = -alpha;
      double a0 = 1.0 + alpha;
      double a1 = -2.0 * cosW;
      double a2 = 1.0 - alpha;

      return new BiquadState(b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0);
    }

    public double Process(double input)
    {
      double output = _b0 * input + _z1;
      _z1 = _b1 * input - _a1 * output + _z2;
      _z2 = _b2 * input - _a2 * output;
      return output;
    }
  }
}
