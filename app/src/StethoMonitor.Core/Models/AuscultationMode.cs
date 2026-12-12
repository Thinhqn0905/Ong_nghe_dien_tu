namespace StethoMonitor.Core.Models;

/// <summary>
/// Acoustic filtering mode for auscultation.
/// </summary>
public enum AuscultationMode
{
    /// <summary>Full-band raw signal with DC blocking only.</summary>
    Raw = 0,

    /// <summary>Heart auscultation bandpass (20-500 Hz).</summary>
    Heart = 1,

    /// <summary>Lung auscultation bandpass (50-2000 Hz).</summary>
    Lung = 2
}
