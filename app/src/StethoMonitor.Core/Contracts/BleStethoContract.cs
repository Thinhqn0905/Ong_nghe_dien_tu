using System.Buffers.Binary;
using System.Text.Json;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Contracts;

/// <summary>
/// Shared BLE GATT protocol contract between ESP32-S3 NimBLE firmware and StethoMonitor app.
/// </summary>
public static class BleStethoContract
{
    /// <summary>Primary StethoMonitor BLE GATT service UUID.</summary>
    public static readonly Guid ServiceUuid = Guid.Parse("57E70001-0000-1000-8000-00805F9B34FB");

    /// <summary>Control characteristic UUID (Write / Write Without Response, 4-byte binary commands).</summary>
    public static readonly Guid ControlCharUuid = Guid.Parse("57E70002-0000-1000-8000-00805F9B34FB");

    /// <summary>Audio stream characteristic UUID (Notify, seq_u32_le | sample_index_u32_le | PCM16_LE[]).</summary>
    public static readonly Guid AudioCharUuid = Guid.Parse("57E70003-0000-1000-8000-00805F9B34FB");

    /// <summary>Status telemetry characteristic UUID (Read / Notify, UTF-8 JSON).</summary>
    public static readonly Guid StatusCharUuid = Guid.Parse("57E70004-0000-1000-8000-00805F9B34FB");

    /// <summary>Default advertised BLE peripheral device name.</summary>
    public const string DefaultDeviceName = "StethoMonitor-S3";

    private const byte CmdStart = 0x01;
    private const byte CmdStop = 0x02;
    private const byte CmdSetMode = 0x03;
    private const byte CmdSetGain = 0x04;
    private const byte CmdReqStatus = 0x05;

    private const int AudioHeaderBytes = 8;
    private const float Int16Scale = 32768f;

    /// <summary>
    /// Builds the 4-byte START command: [0x01, mode, rateCode, sensorCode].
    /// Rate code: 0 = 16000 Hz, 1 = 8000 Hz.
    /// Sensor code: 0 = ICS43434, 1 = ICS40730, 2 = Dual.
    /// </summary>
    public static byte[] BuildStartCommand(AuscultationMode mode, int sampleRateHz, SensorChannel sensor)
    {
        byte rateCode = sampleRateHz switch
        {
            16000 => 0,
            8000 => 1,
            _ => throw new ArgumentOutOfRangeException(nameof(sampleRateHz), sampleRateHz, "Sample rate must be 16000 or 8000 Hz.")
        };

        byte sensorCode = sensor switch
        {
            SensorChannel.Ics43434Digital => 0,
            SensorChannel.Ics40730Analog => 1,
            SensorChannel.Dual => 2,
            SensorChannel.Inmp441Legacy => 0,
            _ => throw new ArgumentOutOfRangeException(nameof(sensor), sensor, "Unsupported sensor channel.")
        };

        return [CmdStart, (byte)mode, rateCode, sensorCode];
    }

    /// <summary>
    /// Builds the 4-byte STOP command: [0x02, 0x00, 0x00, 0x00].
    /// </summary>
    public static byte[] BuildStopCommand() => [CmdStop, 0x00, 0x00, 0x00];

    /// <summary>
    /// Builds the 4-byte SET_MODE command: [0x03, mode, 0x00, 0x00].
    /// </summary>
    public static byte[] BuildSetModeCommand(AuscultationMode mode) => [CmdSetMode, (byte)mode, 0x00, 0x00];

    /// <summary>
    /// Builds the 4-byte SET_GAIN command: [0x04, clampedGainDb_i8, 0x00, 0x00], clamped to [-12, +24] dB.
    /// </summary>
    public static byte[] BuildSetGainCommand(sbyte gainDb)
    {
        sbyte clamped = (sbyte)Math.Clamp((int)gainDb, -12, 24);
        return [CmdSetGain, unchecked((byte)clamped), 0x00, 0x00];
    }

    /// <summary>
    /// Builds the 4-byte REQ_STATUS command: [0x05, 0x00, 0x00, 0x00].
    /// </summary>
    public static byte[] BuildStatusRequestCommand() => [CmdReqStatus, 0x00, 0x00, 0x00];

    /// <summary>
    /// Parses a BLE Audio notification payload formatted as:
    /// bytes 0..3 = seq_u32_le, bytes 4..7 = sample_index_u32_le, bytes 8..N = PCM16_LE[].
    /// Samples are normalized by dividing by 32768f.
    /// </summary>
    public static bool TryParseAudioPacket(
        ReadOnlySpan<byte> data,
        int sampleRateHz,
        SensorChannel channel,
        out AudioFrame? frame)
    {
        frame = null;
        if (sampleRateHz <= 0 || data.Length <= AudioHeaderBytes)
        {
            return false;
        }

        int payloadBytes = data.Length - AudioHeaderBytes;
        if ((payloadBytes & 1) != 0)
        {
            return false;
        }

        uint sequence = BinaryPrimitives.ReadUInt32LittleEndian(data.Slice(0, 4));
        uint sampleIndex = BinaryPrimitives.ReadUInt32LittleEndian(data.Slice(4, 4));

        int sampleCount = payloadBytes / 2;
        float[] samples = new float[sampleCount];
        ReadOnlySpan<byte> payload = data.Slice(AudioHeaderBytes);

        for (int i = 0; i < sampleCount; i++)
        {
            short pcm = BinaryPrimitives.ReadInt16LittleEndian(payload.Slice(i * 2, 2));
            samples[i] = pcm / Int16Scale;
        }

        long timestampMs = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
        frame = new AudioFrame(timestampMs, sequence, sampleIndex, sampleRateHz, samples, channel);
        return true;
    }

    /// <summary>
    /// Parses a UTF-8 JSON payload from the BLE Status characteristic into a <see cref="DeviceStatus"/>.
    /// </summary>
    public static bool TryParseStatusJson(string json, out DeviceStatus? status)
    {
        status = null;
        if (string.IsNullOrWhiteSpace(json))
        {
            return false;
        }

        try
        {
            using JsonDocument doc = JsonDocument.Parse(json);
            JsonElement root = doc.RootElement;
            if (root.ValueKind != JsonValueKind.Object)
            {
                return false;
            }

            string sensor = GetString(root, "sensor", "UNKNOWN");
            AuscultationMode mode = ParseMode(root);
            int fs = GetInt32(root, "fs", 16000);
            string enc = GetString(root, "enc", "pcm16");
            int vbatMv = GetInt32(root, "vbat_mv", 0);
            string vbatState = GetString(root, "vbat_state", "UNKNOWN");
            uint seq = GetUInt32(root, "seq", 0);
            uint drops = GetUInt32(root, "drops", 0);
            uint clip = GetUInt32(root, "clip", 0);
            int mtu = GetInt32(root, "mtu", 23);

            status = new DeviceStatus(
                Sensor: sensor,
                Mode: mode,
                SampleRateHz: fs,
                Encoding: enc,
                VbatMv: vbatMv,
                VbatState: vbatState,
                Sequence: seq,
                Drops: drops,
                ClipCount: clip,
                Mtu: mtu);
            return true;
        }
        catch (JsonException)
        {
            return false;
        }
    }

    private static AuscultationMode ParseMode(JsonElement root)
    {
        if (!TryGetPropertyIgnoreCase(root, "mode", out JsonElement elem))
        {
            return AuscultationMode.Raw;
        }

        if (elem.ValueKind == JsonValueKind.Number && elem.TryGetInt32(out int num))
        {
            return Enum.IsDefined(typeof(AuscultationMode), num)
                ? (AuscultationMode)num
                : AuscultationMode.Raw;
        }

        if (elem.ValueKind == JsonValueKind.String)
        {
            string? text = elem.GetString();
            if (string.Equals(text, "heart", StringComparison.OrdinalIgnoreCase))
            {
                return AuscultationMode.Heart;
            }

            if (string.Equals(text, "lung", StringComparison.OrdinalIgnoreCase))
            {
                return AuscultationMode.Lung;
            }

            if (string.Equals(text, "raw", StringComparison.OrdinalIgnoreCase))
            {
                return AuscultationMode.Raw;
            }
        }

        return AuscultationMode.Raw;
    }

    private static string GetString(JsonElement root, string name, string fallback)
    {
        if (TryGetPropertyIgnoreCase(root, name, out JsonElement elem) && elem.ValueKind == JsonValueKind.String)
        {
            return elem.GetString() ?? fallback;
        }

        return fallback;
    }

    private static int GetInt32(JsonElement root, string name, int fallback)
    {
        if (TryGetPropertyIgnoreCase(root, name, out JsonElement elem)
            && elem.ValueKind == JsonValueKind.Number
            && elem.TryGetInt32(out int value))
        {
            return value;
        }

        return fallback;
    }

    private static uint GetUInt32(JsonElement root, string name, uint fallback)
    {
        if (TryGetPropertyIgnoreCase(root, name, out JsonElement elem)
            && elem.ValueKind == JsonValueKind.Number
            && elem.TryGetUInt32(out uint value))
        {
            return value;
        }

        return fallback;
    }

    private static bool TryGetPropertyIgnoreCase(JsonElement obj, string name, out JsonElement value)
    {
        if (obj.TryGetProperty(name, out value))
        {
            return true;
        }

        foreach (JsonProperty prop in obj.EnumerateObject())
        {
            if (string.Equals(prop.Name, name, StringComparison.OrdinalIgnoreCase))
            {
                value = prop.Value;
                return true;
            }
        }

        value = default;
        return false;
    }
}
