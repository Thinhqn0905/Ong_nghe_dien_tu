namespace StethoMonitor.Core.Models;

/// <summary>
/// Physical microphone or acquisition channel reported by firmware.
/// </summary>
public enum SensorChannel
{
    /// <summary>Primary digital MEMS microphone (TDK InvenSense ICS-43434).</summary>
    Ics43434Digital = 0,

    /// <summary>Reference analog MEMS microphone + AFE + PCM1808 ADC (ICS-40730).</summary>
    Ics40730Analog = 1,

    /// <summary>Dual synchronized capture combining digital and analog channels.</summary>
    Dual = 2,

    /// <summary>Legacy digital MEMS microphone (INMP441).</summary>
    Inmp441Legacy = 3
}
