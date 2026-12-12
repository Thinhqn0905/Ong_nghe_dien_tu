namespace StethoMonitor.Core.Models;

/// <summary>
/// Integrated RMS band energies in dBFS across auscultation-relevant frequency sub-bands.
/// </summary>
/// <param name="SubLow20To60Db">Sub-low acoustic energy in 20-60 Hz (S1/S3/S4 fundamentals).</param>
/// <param name="Heart60To500Db">Primary heart acoustic energy in 60-500 Hz (S1/S2/murmurs).</param>
/// <param name="Lung500To2000Db">Lung acoustic energy in 500-2000 Hz (vesicular, wheezes, crackles).</param>
public sealed record BandEnergies(
    double SubLow20To60Db,
    double Heart60To500Db,
    double Lung500To2000Db);

/// <summary>
/// Single-sided FFT magnitude spectrum snapshot and summary metrics.
/// </summary>
/// <param name="FrequenciesHz">Bin center frequencies in Hz from 0 to Nyquist.</param>
/// <param name="MagnitudesDb">Single-sided bin magnitudes in dBFS.</param>
/// <param name="Bands">Integrated band energies in dBFS.</param>
/// <param name="PeakFrequencyHz">Dominant non-DC peak frequency in Hz.</param>
public sealed record SpectrumSnapshot(
    double[] FrequenciesHz,
    double[] MagnitudesDb,
    BandEnergies Bands,
    double PeakFrequencyHz);
