namespace StethoMonitor.Core.Dsp;

/// <summary>
/// Streaming heart rate estimator for heart-bandpass-filtered PCG signals (20-500 Hz).
/// Computes a normalized Shannon energy envelope with moving-average smoothing, adaptive peak detection
/// with a 300 ms refractory window, and S1-S2 systole pairing to estimate cardiac BPM in [40, 180] BPM.
/// </summary>
public sealed class HeartRateEstimator
{
    private const double EnvelopeRateHz = 200.0; // 5 ms per envelope bin
    private const double WindowSeconds = 6.0;
    private const int MaxBins = (int)(EnvelopeRateHz * WindowSeconds); // 1200 bins = 6 seconds
    private const int MinBinsForEstimate = (int)(EnvelopeRateHz * 2.0); // >= 2 seconds of data
    private const double RefractorySeconds = 0.300; // 300 ms -> max 200 BPM
    private const double SystoleMaxSeconds = 0.360; // S1->S2 systole pairing threshold
    private const double MinValidBpm = 40.0;
    private const double MaxValidBpm = 180.0;

    private readonly record struct EnvelopeBin(double SumX2, double SumX2LogX2, double MaxAbs, int Count);

    private readonly object _sync = new();
    private readonly EnvelopeBin[] _ring = new EnvelopeBin[MaxBins];
    private int _ringWrite;
    private int _ringCount;

    private int _lastSampleRateHz;
    private int _samplesPerBin;
    private double _accSumX2;
    private double _accSumX2LogX2;
    private double _accMaxAbs;
    private int _accCount;

    private double _latestBpm;
    private bool _isValid;

    /// <summary>Gets the most recent estimated heart rate in beats per minute (0 when invalid).</summary>
    public double LatestBpm
    {
        get
        {
            lock (_sync)
            {
                return _latestBpm;
            }
        }
    }

    /// <summary>Gets whether <see cref="LatestBpm"/> currently represents a valid heart rate estimate.</summary>
    public bool IsValid
    {
        get
        {
            lock (_sync)
            {
                return _isValid;
            }
        }
    }

    /// <summary>
    /// Clears all buffered envelope history and resets BPM validity.
    /// </summary>
    public void Reset()
    {
        lock (_sync)
        {
            ResetUnsafe();
        }
    }

    /// <summary>
    /// Feeds a block of heart-filtered PCG samples and returns the updated BPM estimate (or 0 if not yet valid).
    /// </summary>
    public double Update(ReadOnlySpan<float> heartFilteredSamples, int sampleRateHz)
    {
        if (sampleRateHz <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(sampleRateHz), sampleRateHz, "Sample rate must be positive.");
        }

        lock (_sync)
        {
            if (_lastSampleRateHz != sampleRateHz)
            {
                ResetUnsafe();
                _lastSampleRateHz = sampleRateHz;
                _samplesPerBin = Math.Max(1, (int)Math.Round(sampleRateHz / EnvelopeRateHz));
            }

            if (heartFilteredSamples.IsEmpty)
            {
                return _latestBpm;
            }

            int spb = _samplesPerBin;
            bool addedBin = false;

            for (int i = 0; i < heartFilteredSamples.Length; i++)
            {
                double x = heartFilteredSamples[i];
                double absX = Math.Abs(x);
                double x2 = x * x;

                _accSumX2 += x2;
                if (x2 > 1e-18)
                {
                    _accSumX2LogX2 += x2 * Math.Log(x2);
                }

                if (absX > _accMaxAbs)
                {
                    _accMaxAbs = absX;
                }

                _accCount++;

                if (_accCount >= spb)
                {
                    _ring[_ringWrite] = new EnvelopeBin(_accSumX2, _accSumX2LogX2, _accMaxAbs, _accCount);
                    _ringWrite = (_ringWrite + 1) % MaxBins;
                    if (_ringCount < MaxBins)
                    {
                        _ringCount++;
                    }

                    _accSumX2 = 0.0;
                    _accSumX2LogX2 = 0.0;
                    _accMaxAbs = 0.0;
                    _accCount = 0;
                    addedBin = true;
                }
            }

            if (addedBin && _ringCount >= MinBinsForEstimate)
            {
                RecomputeEstimateUnsafe();
            }

            return _latestBpm;
        }
    }

    private void RecomputeEstimateUnsafe()
    {
        int n = _ringCount;
        int start = (_ringWrite - n + MaxBins) % MaxBins;

        double globalMaxAbs = 0.0;
        for (int i = 0; i < n; i++)
        {
            double m = _ring[(start + i) % MaxBins].MaxAbs;
            if (m > globalMaxAbs)
            {
                globalMaxAbs = m;
            }
        }

        if (globalMaxAbs < 1e-4)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        // Exact sample-level normalized Shannon energy:
        // -(x/M)^2 * ln((x/M)^2) = (1/M^2) * (2*ln(M)*x^2 - x^2*ln(x^2)), using M = 1.05 * max(|x|).
        double scaleM = globalMaxAbs * 1.05;
        double invM2 = 1.0 / (scaleM * scaleM);
        double twoLnM = 2.0 * Math.Log(scaleM);

        double[] shannon = new double[n];
        for (int i = 0; i < n; i++)
        {
            EnvelopeBin bin = _ring[(start + i) % MaxBins];
            if (bin.Count > 0)
            {
                double e = invM2 * ((twoLnM * bin.SumX2) - bin.SumX2LogX2) / bin.Count;
                shannon[i] = Math.Max(0.0, e);
            }
        }

        // Centered ~55 ms moving average (11 bins at 200 Hz) to fuse each S1/S2 burst into one clean lobe.
        const int halfWin = 5;
        double[] smooth = new double[n];
        double runningSum = 0.0;
        int winLeft = 0;
        int winRight = -1;

        for (int i = 0; i < n; i++)
        {
            int targetRight = Math.Min(n - 1, i + halfWin);
            while (winRight < targetRight)
            {
                winRight++;
                runningSum += shannon[winRight];
            }

            int targetLeft = Math.Max(0, i - halfWin);
            while (winLeft < targetLeft)
            {
                runningSum -= shannon[winLeft];
                winLeft++;
            }

            smooth[i] = runningSum / (winRight - winLeft + 1);
        }

        // Compute mean, std, and max of smoothed envelope.
        double mean = 0.0;
        double maxEnv = 0.0;
        for (int i = 0; i < n; i++)
        {
            double v = smooth[i];
            mean += v;
            if (v > maxEnv)
            {
                maxEnv = v;
            }
        }

        mean /= n;
        double variance = 0.0;
        for (int i = 0; i < n; i++)
        {
            double d = smooth[i] - mean;
            variance += d * d;
        }

        double std = Math.Sqrt(variance / n);

        // Guard against flat noise/continuous tones without distinct pulsatile heartbeats.
        if (maxEnv <= 1e-9 || maxEnv < mean * 1.6 || std < mean * 0.25)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        double threshold = Math.Max(mean + (0.45 * std), maxEnv * 0.22);
        double binDtSeconds = _samplesPerBin / (double)_lastSampleRateHz;
        int refractoryBins = Math.Max(1, (int)Math.Round(RefractorySeconds / binDtSeconds));

        var rawPeaks = DetectPeaks(smooth, threshold, refractoryBins);
        if (rawPeaks.Count < 2)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        List<double> rrIntervals = ExtractCardiacIntervalsSeconds(rawPeaks, binDtSeconds);
        if (rrIntervals.Count == 0)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        rrIntervals.Sort();
        double medianRr = rrIntervals.Count % 2 == 1
            ? rrIntervals[rrIntervals.Count / 2]
            : 0.5 * (rrIntervals[(rrIntervals.Count / 2) - 1] + rrIntervals[rrIntervals.Count / 2]);

        if (medianRr <= 0.0)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        double bpm = 60.0 / medianRr;
        if (bpm < MinValidBpm || bpm > MaxValidBpm)
        {
            _isValid = false;
            _latestBpm = 0.0;
            return;
        }

        _latestBpm = bpm;
        _isValid = true;
    }

    private static List<int> DetectPeaks(double[] env, double threshold, int refractoryBins)
    {
        var peaks = new List<int>();
        int n = env.Length;

        for (int i = 1; i < n - 1; i++)
        {
            double v = env[i];
            if (v < threshold)
            {
                continue;
            }

            if (v >= env[i - 1] && v > env[i + 1])
            {
                if (peaks.Count == 0)
                {
                    peaks.Add(i);
                }
                else
                {
                    int prevIdx = peaks[^1];
                    if (i - prevIdx >= refractoryBins)
                    {
                        peaks.Add(i);
                    }
                    else if (v > env[prevIdx])
                    {
                        // Within the refractory window, keep the stronger local maximum.
                        peaks[^1] = i;
                    }
                }
            }
        }

        return peaks;
    }

    private static List<double> ExtractCardiacIntervalsSeconds(List<int> peaks, double binDtSeconds)
    {
        int m = peaks.Count;
        double[] rawDt = new double[m - 1];
        bool hasShortInterval = false;
        double minDt = double.PositiveInfinity;
        double maxDt = 0.0;

        for (int i = 0; i < m - 1; i++)
        {
            double dt = (peaks[i + 1] - peaks[i]) * binDtSeconds;
            rawDt[i] = dt;
            if (dt < SystoleMaxSeconds)
            {
                hasShortInterval = true;
            }

            if (dt < minDt) minDt = dt;
            if (dt > maxDt) maxDt = dt;
        }

        // Detect whether peaks include both S1 and S2 (short systole < 360 ms alternating with longer diastole)
        // versus uniform rapid heartbeats (e.g. 170 BPM where every RR is ~353 ms).
        bool isS1S2Paired = hasShortInterval && (maxDt > minDt * 1.25);

        if (!isS1S2Paired)
        {
            var direct = new List<double>(rawDt.Length);
            foreach (double dt in rawDt)
            {
                if (dt >= (60.0 / MaxValidBpm) && dt <= (60.0 / MinValidBpm))
                {
                    direct.Add(dt);
                }
            }

            return direct;
        }

        // Walk peaks and pair each S1 with its following S2 (< 360 ms), keeping S1 times for S1->S1 RR intervals.
        var s1Indices = new List<int>();
        int idx = 0;

        // If the window begins on a lone S2 (long gap first, followed by a short S1->S2 pair), skip the leading S2.
        if (m >= 3 && rawDt[0] >= SystoleMaxSeconds && rawDt[1] < SystoleMaxSeconds)
        {
            idx = 1;
        }

        while (idx < m)
        {
            s1Indices.Add(peaks[idx]);
            if (idx + 1 < m && ((peaks[idx + 1] - peaks[idx]) * binDtSeconds) < SystoleMaxSeconds)
            {
                idx += 2; // Skip paired S2
            }
            else
            {
                idx += 1;
            }
        }

        var pairedRr = new List<double>();
        for (int i = 0; i < s1Indices.Count - 1; i++)
        {
            double rr = (s1Indices[i + 1] - s1Indices[i]) * binDtSeconds;
            if (rr >= (60.0 / MaxValidBpm) && rr <= (60.0 / MinValidBpm))
            {
                pairedRr.Add(rr);
            }
        }

        return pairedRr;
    }

    private void ResetUnsafe()
    {
        Array.Clear(_ring);
        _ringWrite = 0;
        _ringCount = 0;
        _accSumX2 = 0.0;
        _accSumX2LogX2 = 0.0;
        _accMaxAbs = 0.0;
        _accCount = 0;
        _latestBpm = 0.0;
        _isValid = false;
    }
}
