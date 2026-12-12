using System.Buffers.Binary;
using System.Text;
using StethoMonitor.Core.Models;

namespace StethoMonitor.Core.Contracts;

/// <summary>
/// Streaming state-machine decoder for ESP32-S3 binary USB Serial / UART wire frames
/// (<c>I2S2</c>, <c>I2S3</c>, <c>I2S4</c>, <c>I2S5</c>, and <c>PWR1</c> power records)
/// with IEEE 802.3 CRC32 verification (polynomial 0xEDB88320, matching zlib and ESP ROM CRC32).
/// </summary>
public sealed class WireProtocolDecoder
{
    private const int MagicLength = 4;
    private const int PowerRecordBytes = 20;
    private const int HeaderV2Bytes = 60;
    private const int HeaderV3Bytes = 64;
    private const int HeaderV4Bytes = 72;
    private const int HeaderV5Bytes = 128;
    private const int ExpectedBlockSamples = 256;
    private const uint VbatInvalid = 0xFFFFFFFFu;
    private const uint I2S5FlagSettling = 1u << 0;
    private const uint I2S5FlagEnd = 1u << 1;
    private const uint I2S5FlagFailed = 1u << 2;
    private const uint PowerBootFlag = 1u << 8;
    private const float Signed24Scale = 8388608f;

    private static readonly byte[] MagicI2S2 = "I2S2"u8.ToArray();
    private static readonly byte[] MagicI2S3 = "I2S3"u8.ToArray();
    private static readonly byte[] MagicI2S4 = "I2S4"u8.ToArray();
    private static readonly byte[] MagicI2S5 = "I2S5"u8.ToArray();
    private static readonly byte[] MagicPwr1 = "PWR1"u8.ToArray();

    private static readonly string[] PowerStates = ["NORMAL", "WARN", "STOP", "BYPASS"];
    private static readonly uint[] Crc32Table = BuildCrc32Table();

    private readonly object _sync = new();
    private readonly List<byte> _buffer = new(4096);
    private uint _crcErrors;
    private uint _headerErrors;
    private DeviceStatus? _lastStatus;

    /// <summary>Gets the cumulative count of CRC32 mismatches encountered.</summary>
    public uint CrcErrors
    {
        get
        {
            lock (_sync)
            {
                return _crcErrors;
            }
        }
    }

    /// <summary>Gets the cumulative count of malformed frame headers encountered.</summary>
    public uint HeaderErrors
    {
        get
        {
            lock (_sync)
            {
                return _headerErrors;
            }
        }
    }

    /// <summary>Gets the most recent device status synthesized from wire headers or <c>PWR1</c> records.</summary>
    public DeviceStatus? LastStatus
    {
        get
        {
            lock (_sync)
            {
                return _lastStatus;
            }
        }
    }

    /// <summary>
    /// Resets the internal streaming buffer, error counters, and last status.
    /// </summary>
    public void Reset()
    {
        lock (_sync)
        {
            _buffer.Clear();
            _crcErrors = 0;
            _headerErrors = 0;
            _lastStatus = null;
        }
    }

    /// <summary>
    /// Feeds raw bytes from a serial/USB stream and returns any complete, CRC-validated audio frames.
    /// </summary>
    public IReadOnlyList<AudioFrame> Feed(ReadOnlySpan<byte> chunk)
    {
        lock (_sync)
        {
            if (!chunk.IsEmpty)
            {
                int oldCount = _buffer.Count;
                _buffer.EnsureCapacity(oldCount + chunk.Length);
                for (int i = 0; i < chunk.Length; i++)
                {
                    _buffer.Add(chunk[i]);
                }
            }

            if (_buffer.Count < MagicLength)
            {
                return Array.Empty<AudioFrame>();
            }

            var frames = new List<AudioFrame>();
            int cursor = 0;

            while (cursor <= _buffer.Count - MagicLength)
            {
                ReadOnlySpan<byte> span = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_buffer).Slice(cursor);
                int markerOffset = FindEarliestMagic(span);

                if (markerOffset < 0)
                {
                    // Keep the last 3 bytes in case a magic header straddles the chunk boundary.
                    cursor = Math.Max(cursor, _buffer.Count - (MagicLength - 1));
                    break;
                }

                cursor += markerOffset;
                span = System.Runtime.InteropServices.CollectionsMarshal.AsSpan(_buffer).Slice(cursor);

                if (span.Length < MagicLength)
                {
                    break;
                }

                if (span.StartsWith(MagicPwr1))
                {
                    if (span.Length < PowerRecordBytes)
                    {
                        break;
                    }

                    if (TryDecodePowerRecord(span))
                    {
                        cursor += PowerRecordBytes;
                    }
                    else
                    {
                        cursor += 1;
                    }

                    continue;
                }

                if (span.StartsWith(MagicI2S5))
                {
                    if (span.Length < HeaderV5Bytes)
                    {
                        break;
                    }

                    var result = TryDecodeI2S5(span, out AudioFrame? frame, out int consumed);
                    if (result == DecodeStepResult.NeedMoreData)
                    {
                        break;
                    }

                    if (result == DecodeStepResult.Success)
                    {
                        if (frame is not null)
                        {
                            frames.Add(frame);
                        }

                        cursor += consumed;
                    }
                    else
                    {
                        cursor += 1;
                    }

                    continue;
                }

                // I2S2, I2S3, or I2S4
                int expectedVersion;
                int expectedHeaderSize;
                if (span.StartsWith(MagicI2S2))
                {
                    expectedVersion = 2;
                    expectedHeaderSize = HeaderV2Bytes;
                }
                else if (span.StartsWith(MagicI2S3))
                {
                    expectedVersion = 3;
                    expectedHeaderSize = HeaderV3Bytes;
                }
                else if (span.StartsWith(MagicI2S4))
                {
                    expectedVersion = 4;
                    expectedHeaderSize = HeaderV4Bytes;
                }
                else
                {
                    cursor += 1;
                    continue;
                }

                if (span.Length < expectedHeaderSize)
                {
                    break;
                }

                var v24Result = TryDecodeI2S2To4(span, expectedVersion, expectedHeaderSize, out AudioFrame? v24Frame, out int v24Consumed);
                if (v24Result == DecodeStepResult.NeedMoreData)
                {
                    break;
                }

                if (v24Result == DecodeStepResult.Success)
                {
                    if (v24Frame is not null)
                    {
                        frames.Add(v24Frame);
                    }

                    cursor += v24Consumed;
                }
                else
                {
                    cursor += 1;
                }
            }

            if (cursor > 0)
            {
                _buffer.RemoveRange(0, cursor);
            }

            return frames;
        }
    }

    private enum DecodeStepResult
    {
        Success,
        NeedMoreData,
        Error
    }

    private bool TryDecodePowerRecord(ReadOnlySpan<byte> span)
    {
        uint nextSeq = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(4, 4));
        uint vbatRaw = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(8, 4));
        uint statusFlags = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(12, 4));
        uint expectedCrc = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(16, 4));

        uint computedCrc = ComputeCrc32(span.Slice(0, 16));
        if (computedCrc != expectedCrc)
        {
            _crcErrors++;
            return false;
        }

        uint stateCode = statusFlags & ~PowerBootFlag;
        if (stateCode >= PowerStates.Length)
        {
            _headerErrors++;
            return false;
        }

        int vbatMv = vbatRaw == VbatInvalid ? 0 : (int)vbatRaw;
        string state = PowerStates[stateCode];

        _lastStatus = _lastStatus is null
            ? new DeviceStatus("UNKNOWN", AuscultationMode.Raw, 16000, "dma_s24_i32le", vbatMv, state, nextSeq, 0, 0, 0)
            : _lastStatus with { VbatMv = vbatMv, VbatState = state, Sequence = nextSeq };

        return true;
    }

    private DecodeStepResult TryDecodeI2S2To4(
        ReadOnlySpan<byte> span,
        int expectedVersion,
        int expectedHeaderSize,
        out AudioFrame? frame,
        out int consumedBytes)
    {
        frame = null;
        consumedBytes = 0;

        ushort version = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(4, 2));
        ushort headerSize = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(6, 2));
        uint sequence = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(8, 4));
        uint sampleCount = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(12, 4));
        uint fsHz = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(16, 4));
        byte backend = span[20];
        byte fmt = span[21];
        byte slot = span[22];
        byte representation = span[23];
        string adcMpn = DecodeAsciiField(span.Slice(24, 8));

        if (version != expectedVersion
            || headerSize != expectedHeaderSize
            || sampleCount != ExpectedBlockSamples
            || fsHz == 0
            || fmt != 1
            || slot > 1
            || representation != 1
            || !TryMapSensor(backend, adcMpn, out SensorChannel channel))
        {
            _headerErrors++;
            return DecodeStepResult.Error;
        }

        int payloadBytes = (int)(sampleCount * 4u);
        int totalBytes = expectedHeaderSize + payloadBytes;
        if (span.Length < totalBytes)
        {
            return DecodeStepResult.NeedMoreData;
        }

        uint expectedCrc = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(expectedHeaderSize - 4, 4));
        uint crc = UpdateCrc32(0u, span.Slice(0, expectedHeaderSize - 4));
        crc = UpdateCrc32(crc, span.Slice(expectedHeaderSize, payloadBytes));

        if (crc != expectedCrc)
        {
            _crcErrors++;
            return DecodeStepResult.Error;
        }

        uint droppedPackets = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(48, 4));
        int vbatMv = _lastStatus?.VbatMv ?? 0;
        string vbatState = _lastStatus?.VbatState ?? "UNKNOWN";

        if (expectedVersion == 4)
        {
            uint vbatBypass = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(60, 4));
            uint vbatRaw = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(64, 4));
            vbatMv = vbatRaw == VbatInvalid ? 0 : (int)vbatRaw;
            vbatState = vbatBypass == 1 ? "BYPASS" : DeriveVbatState(vbatRaw);
        }

        float[] samples = UnpackSigned24MsbDmaWords(span.Slice(expectedHeaderSize, payloadBytes), (int)sampleCount);
        long timestampMs = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
        uint sampleIndex = unchecked(sequence * sampleCount);

        _lastStatus = new DeviceStatus(
            Sensor: adcMpn,
            Mode: AuscultationMode.Raw,
            SampleRateHz: (int)fsHz,
            Encoding: "dma_s24_i32le",
            VbatMv: vbatMv,
            VbatState: vbatState,
            Sequence: sequence,
            Drops: droppedPackets,
            ClipCount: 0,
            Mtu: 0);

        frame = new AudioFrame(timestampMs, sequence, sampleIndex, (int)fsHz, samples, channel);
        consumedBytes = totalBytes;
        return DecodeStepResult.Success;
    }

    private DecodeStepResult TryDecodeI2S5(
        ReadOnlySpan<byte> span,
        out AudioFrame? frame,
        out int consumedBytes)
    {
        frame = null;
        consumedBytes = 0;

        ushort version = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(4, 2));
        ushort headerBytes = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(6, 2));
        uint fsHz = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(12, 4));
        ulong sequence64 = BinaryPrimitives.ReadUInt64LittleEndian(span.Slice(24, 8));
        ulong firstStreamSample64 = BinaryPrimitives.ReadUInt64LittleEndian(span.Slice(32, 8));
        uint sampleCount = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(64, 4));
        uint flags = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(68, 4));
        byte sensorId = span[72];
        byte fmt = span[73];
        byte slot = span[74];
        byte representation = span[75];
        string adcMpn = DecodeAsciiField(span.Slice(84, 8));

        bool isEnd = (flags & I2S5FlagEnd) != 0;
        bool validFlags = (flags & ~(I2S5FlagSettling | I2S5FlagEnd | I2S5FlagFailed)) == 0
                          && (!((flags & I2S5FlagFailed) != 0) || isEnd)
                          && (!((flags & I2S5FlagSettling) != 0) || !isEnd);

        uint expectedSamples = isEnd ? 0u : (uint)ExpectedBlockSamples;

        if (version != 5
            || headerBytes != HeaderV5Bytes
            || !validFlags
            || sampleCount != expectedSamples
            || fsHz == 0
            || fmt != 1
            || slot > 1
            || representation != 1
            || !TryMapSensor(sensorId, adcMpn, out SensorChannel channel))
        {
            _headerErrors++;
            return DecodeStepResult.Error;
        }

        int payloadBytes = (int)(sampleCount * 4u);
        int totalBytes = HeaderV5Bytes + payloadBytes;
        if (span.Length < totalBytes)
        {
            return DecodeStepResult.NeedMoreData;
        }

        uint expectedCrc = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(124, 4));
        uint crc = UpdateCrc32(0u, span.Slice(0, 124));
        if (payloadBytes > 0)
        {
            crc = UpdateCrc32(crc, span.Slice(HeaderV5Bytes, payloadBytes));
        }

        if (crc != expectedCrc)
        {
            _crcErrors++;
            return DecodeStepResult.Error;
        }

        uint clipHits = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(96, 4));
        uint droppedPackets = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(108, 4));
        uint usbDroppedPackets = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(116, 4));
        uint vbatRaw = BinaryPrimitives.ReadUInt32LittleEndian(span.Slice(120, 4));

        int vbatMv = vbatRaw == VbatInvalid ? 0 : (int)vbatRaw;
        string vbatState = DeriveVbatState(vbatRaw);

        _lastStatus = new DeviceStatus(
            Sensor: adcMpn,
            Mode: AuscultationMode.Raw,
            SampleRateHz: (int)fsHz,
            Encoding: "dma_s24_i32le",
            VbatMv: vbatMv,
            VbatState: vbatState,
            Sequence: unchecked((uint)sequence64),
            Drops: unchecked(droppedPackets + usbDroppedPackets),
            ClipCount: clipHits,
            Mtu: 0);

        if (!isEnd && sampleCount > 0)
        {
            float[] samples = UnpackSigned24MsbDmaWords(span.Slice(HeaderV5Bytes, payloadBytes), (int)sampleCount);
            long timestampMs = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
            frame = new AudioFrame(
                timestampMs,
                unchecked((uint)sequence64),
                unchecked((uint)firstStreamSample64),
                (int)fsHz,
                samples,
                channel);
        }

        consumedBytes = totalBytes;
        return DecodeStepResult.Success;
    }

    private static float[] UnpackSigned24MsbDmaWords(ReadOnlySpan<byte> payload, int sampleCount)
    {
        float[] samples = new float[sampleCount];
        for (int i = 0; i < sampleCount; i++)
        {
            int word = BinaryPrimitives.ReadInt32LittleEndian(payload.Slice(i * 4, 4));
            samples[i] = (word >> 8) / Signed24Scale;
        }

        return samples;
    }

    private static bool TryMapSensor(byte sensorId, string adcMpn, out SensorChannel channel)
    {
        switch (sensorId)
        {
            case 1 when string.Equals(adcMpn, "INMP441", StringComparison.Ordinal):
                channel = SensorChannel.Inmp441Legacy;
                return true;
            case 2 when string.Equals(adcMpn, "PCM1808", StringComparison.Ordinal):
                channel = SensorChannel.Ics40730Analog;
                return true;
            case 3 when string.Equals(adcMpn, "ICS43434", StringComparison.Ordinal):
                channel = SensorChannel.Ics43434Digital;
                return true;
            default:
                channel = default;
                return false;
        }
    }

    private static string DecodeAsciiField(ReadOnlySpan<byte> bytes)
    {
        return Encoding.ASCII.GetString(bytes).TrimEnd('\0');
    }

    private static string DeriveVbatState(uint vbatRaw)
    {
        if (vbatRaw == VbatInvalid)
        {
            return "UNKNOWN";
        }

        if (vbatRaw < 4000u)
        {
            return "STOP";
        }

        if (vbatRaw <= 4100u)
        {
            return "WARN";
        }

        return "NORMAL";
    }

    private static int FindEarliestMagic(ReadOnlySpan<byte> span)
    {
        int best = -1;
        CheckMagic(span, MagicI2S2, ref best);
        CheckMagic(span, MagicI2S3, ref best);
        CheckMagic(span, MagicI2S4, ref best);
        CheckMagic(span, MagicI2S5, ref best);
        CheckMagic(span, MagicPwr1, ref best);
        return best;
    }

    private static void CheckMagic(ReadOnlySpan<byte> span, byte[] magic, ref int best)
    {
        int idx = span.IndexOf(magic);
        if (idx >= 0 && (best < 0 || idx < best))
        {
            best = idx;
        }
    }

    private static uint ComputeCrc32(ReadOnlySpan<byte> data) => UpdateCrc32(0u, data);

    private static uint UpdateCrc32(uint previousCrc, ReadOnlySpan<byte> data)
    {
        uint crc = ~previousCrc;
        for (int i = 0; i < data.Length; i++)
        {
            crc = Crc32Table[(crc ^ data[i]) & 0xFFu] ^ (crc >> 8);
        }

        return ~crc;
    }

    private static uint[] BuildCrc32Table()
    {
        const uint poly = 0xEDB88320u;
        uint[] table = new uint[256];
        for (uint i = 0; i < 256; i++)
        {
            uint c = i;
            for (int k = 0; k < 8; k++)
            {
                c = (c & 1u) != 0 ? (poly ^ (c >> 1)) : (c >> 1);
            }

            table[i] = c;
        }

        return table;
    }
}
