namespace StethoMonitor.Core.Models;

/// <summary>
/// Transport mechanism used to communicate with the stethoscope device.
/// </summary>
public enum ConnectionTransportType
{
    /// <summary>Local synthetic PCG/lung waveform generator for demo and testing.</summary>
    Simulated = 0,

    /// <summary>Bluetooth Low Energy GATT transport (ESP32-S3 NimBLE).</summary>
    Ble = 1,

    /// <summary>USB Serial / UART binary wire protocol (I2S2-I2S5).</summary>
    Serial = 2
}
