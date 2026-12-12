using System.Buffers.Binary;
using System.Text;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Models;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class ProtocolDecoderTests
{
    [Fact]
    public void BleControlCommands_MatchBinaryContract()
    {
        Assert.Equal(new byte[] { 0x01, 0x01, 0x00, 0x00 }, BleStethoContract.BuildStartCommand(AuscultationMode.Heart, 16000, SensorChannel.Ics43434Digital));
        Assert.Equal(new byte[] { 0x01, 0x02, 0x01, 0x02 }, BleStethoContract.BuildStartCommand(AuscultationMode.Lung, 8000, SensorChannel.Dual));
        Assert.Equal(new byte[] { 0x02, 0x00, 0x00, 0x00 }, BleStethoContract.BuildStopCommand());
        Assert.Equal(new byte[] { 0x03, 0x02, 0x00, 0x00 }, BleStethoContract.BuildSetModeCommand(AuscultationMode.Lung));
        Assert.Equal(new byte[] { 0x04, unchecked((byte)(sbyte)-6), 0x00, 0x00 }, BleStethoContract.BuildSetGainCommand(-6));
        Assert.Equal(new byte[] { 0x04, 24, 0x00, 0x00 }, BleStethoContract.BuildSetGainCommand(40)); // clamped to +24
        Assert.Equal(new byte[] { 0x04, unchecked((byte)(sbyte)-12), 0x00, 0x00 }, BleStethoContract.BuildSetGainCommand(-30)); // clamped to -12
        Assert.Equal(new byte[] { 0x05, 0x00, 0x00, 0x00 }, BleStethoContract.BuildStatusRequestCommand());
    }

    [Fact]
    public void BleAudioPacket_RoundtripDecodeAndValidation()
    {
        short[] pcm = [0, 16384, -16384, 32767, -32768];
        byte[] packet = new byte[8 + (pcm.Length * 2)];
        BinaryPrimitives.WriteUInt32LittleEndian(packet.AsSpan(0, 4), 42u);
        BinaryPrimitives.WriteUInt32LittleEndian(packet.AsSpan(4, 4), 4956u);
        for (int i = 0; i < pcm.Length; i++)
        {
            BinaryPrimitives.WriteInt16LittleEndian(packet.AsSpan(8 + (i * 2), 2), pcm[i]);
        }

        bool ok = BleStethoContract.TryParseAudioPacket(packet, 16000, SensorChannel.Ics43434Digital, out AudioFrame? frame);
        Assert.True(ok);
        Assert.NotNull(frame);
        Assert.Equal(42u, frame!.Sequence);
        Assert.Equal(4956u, frame.SampleIndex);
        Assert.Equal(16000, frame.SampleRateHz);
        Assert.Equal(SensorChannel.Ics43434Digital, frame.Channel);
        Assert.Equal(pcm.Length, frame.Samples.Length);
        Assert.Equal(0f, frame.Samples[0]);
        Assert.Equal(0.5f, frame.Samples[1], precision: 5);
        Assert.Equal(-0.5f, frame.Samples[2], precision: 5);
        Assert.Equal(32767f / 32768f, frame.Samples[3], precision: 5);
        Assert.Equal(-1.0f, frame.Samples[4], precision: 5);

        // Odd payload length must fail
        Assert.False(BleStethoContract.TryParseAudioPacket(packet.AsSpan(0, packet.Length - 1), 16000, SensorChannel.Ics43434Digital, out _));
        // Too short must fail
        Assert.False(BleStethoContract.TryParseAudioPacket(packet.AsSpan(0, 8), 16000, SensorChannel.Ics43434Digital, out _));
    }

    [Fact]
    public void BleStatusJson_ParsesContractPayload()
    {
        const string json = """
            {"sensor":"ICS43434","mode":"heart","fs":16000,"enc":"pcm16","vbat_mv":4210,"vbat_state":"NORMAL","seq":123,"drops":0,"clip":2,"mtu":247}
            """;

        bool ok = BleStethoContract.TryParseStatusJson(json, out DeviceStatus? status);
        Assert.True(ok);
        Assert.NotNull(status);
        Assert.Equal("ICS43434", status!.Sensor);
        Assert.Equal(AuscultationMode.Heart, status.Mode);
        Assert.Equal(16000, status.SampleRateHz);
        Assert.Equal("pcm16", status.Encoding);
        Assert.Equal(4210, status.VbatMv);
        Assert.Equal("NORMAL", status.VbatState);
        Assert.Equal(123u, status.Sequence);
        Assert.Equal(0u, status.Drops);
        Assert.Equal(2u, status.ClipCount);
        Assert.Equal(247, status.Mtu);

        Assert.False(BleStethoContract.TryParseStatusJson("not-json", out _));
        Assert.False(BleStethoContract.TryParseStatusJson("", out _));
    }

    [Fact]
    public void WireProtocolDecoder_DecodesI2S2_Ics43434_AcrossFragmentedChunks()
    {
        int[] signed24 = new int[256];
        signed24[0] = 4194304;  // +0.5 FS
        signed24[1] = -4194304; // -0.5 FS
        signed24[2] = -8388608; // -1.0 FS
        signed24[3] = 8388607;  // +0.9999999 FS

        byte[] frameBytes = BuildI2S2Frame(sequence: 7u, sensorId: 3, adcMpn8: "ICS43434", signed24Samples: signed24);
        Assert.Equal(1084, frameBytes.Length);

        // Prepend random noise bytes to verify resync
        byte[] stream = [0xDE, 0xAD, 0xBE, 0xEF, .. frameBytes];

        var decoder = new WireProtocolDecoder();
        var collected = new List<AudioFrame>();

        // Feed in small irregular chunks
        int pos = 0;
        int[] chunkSizes = [7, 13, 50, 200, 300, 1000];
        int c = 0;
        while (pos < stream.Length)
        {
            int take = Math.Min(chunkSizes[c % chunkSizes.Length], stream.Length - pos);
            collected.AddRange(decoder.Feed(stream.AsSpan(pos, take)));
            pos += take;
            c++;
        }

        Assert.Single(collected);
        Assert.Equal(0u, decoder.CrcErrors);
        Assert.Equal(0u, decoder.HeaderErrors);

        AudioFrame f = collected[0];
        Assert.Equal(7u, f.Sequence);
        Assert.Equal(7u * 256u, f.SampleIndex);
        Assert.Equal(16000, f.SampleRateHz);
        Assert.Equal(SensorChannel.Ics43434Digital, f.Channel);
        Assert.Equal(256, f.Samples.Length);
        Assert.Equal(0.5f, f.Samples[0], precision: 6);
        Assert.Equal(-0.5f, f.Samples[1], precision: 6);
        Assert.Equal(-1.0f, f.Samples[2], precision: 6);
        Assert.Equal(8388607f / 8388608f, f.Samples[3], precision: 6);

        Assert.NotNull(decoder.LastStatus);
        Assert.Equal("ICS43434", decoder.LastStatus!.Sensor);
    }

    [Fact]
    public void WireProtocolDecoder_DecodesI2S5_DualIcs43434AndPcm1808_AndRejectsBadCrc()
    {
        int[] digitalSamples = Enumerable.Range(0, 256).Select(i => (i - 128) * 16384).ToArray();
        int[] analogSamples = Enumerable.Range(0, 256).Select(i => (128 - i) * 8192).ToArray();

        byte[] goodDigital = BuildI2S5Frame(sequence: 10ul, sensorId: 3, adcMpn8: "ICS43434", vbatMv: 4180u, signed24Samples: digitalSamples);
        byte[] badCrcFrame = BuildI2S5Frame(sequence: 11ul, sensorId: 3, adcMpn8: "ICS43434", vbatMv: 4180u, signed24Samples: digitalSamples);
        badCrcFrame[200] ^= 0x55; // Corrupt payload byte
        byte[] goodAnalog = BuildI2S5Frame(sequence: 10ul, sensorId: 2, adcMpn8: "PCM1808\0", vbatMv: 4180u, signed24Samples: analogSamples);
        byte[] endFrame = BuildI2S5EndFrame(nextSequence: 12ul, sensorId: 3, adcMpn8: "ICS43434", vbatMv: 4175u);

        Assert.Equal(1152, goodDigital.Length);
        Assert.Equal(1152, goodAnalog.Length);
        Assert.Equal(128, endFrame.Length);

        var decoder = new WireProtocolDecoder();
        byte[] combined = [.. goodDigital, .. badCrcFrame, .. goodAnalog, .. endFrame];
        var frames = decoder.Feed(combined);

        Assert.Equal(2, frames.Count);
        Assert.Equal(1u, decoder.CrcErrors);
        Assert.Equal(0u, decoder.HeaderErrors);

        Assert.Equal(SensorChannel.Ics43434Digital, frames[0].Channel);
        Assert.Equal(10u, frames[0].Sequence);
        Assert.Equal(2560u, frames[0].SampleIndex);
        Assert.Equal(digitalSamples[0] / 8388608f, frames[0].Samples[0], precision: 6);

        Assert.Equal(SensorChannel.Ics40730Analog, frames[1].Channel);
        Assert.Equal(10u, frames[1].Sequence);
        Assert.Equal(analogSamples[0] / 8388608f, frames[1].Samples[0], precision: 6);

        Assert.NotNull(decoder.LastStatus);
        Assert.Equal(4175, decoder.LastStatus!.VbatMv);
        Assert.Equal("NORMAL", decoder.LastStatus.VbatState);
    }

    private static byte[] BuildI2S2Frame(uint sequence, byte sensorId, string adcMpn8, int[] signed24Samples)
    {
        const int headerSize = 60;
        const int payloadSize = 256 * 4;
        byte[] frame = new byte[headerSize + payloadSize];
        Span<byte> s = frame;

        "I2S2"u8.CopyTo(s.Slice(0, 4));
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(4, 2), 2);
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(6, 2), headerSize);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(8, 4), sequence);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(12, 4), 256u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(16, 4), 16000u);
        s[20] = sensorId;
        s[21] = 1; // format
        s[22] = 0; // slot left
        s[23] = 1; // dma_i32le
        Encoding.ASCII.GetBytes(adcMpn8).AsSpan(0, 8).CopyTo(s.Slice(24, 8));
        BinaryPrimitives.WriteInt32LittleEndian(s.Slice(32, 4), 0); // gain_mdb
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(36, 4), 0u); // calibration_id

        for (int i = 0; i < 256; i++)
        {
            int dmaWord = (signed24Samples[i] << 8) | (i & 0xFF); // include arbitrary LSB padding byte
            BinaryPrimitives.WriteInt32LittleEndian(s.Slice(headerSize + (i * 4), 4), dmaWord);
        }

        uint crc = ReferenceCrc32(s.Slice(0, headerSize - 4), s.Slice(headerSize, payloadSize));
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(headerSize - 4, 4), crc);
        return frame;
    }

    private static byte[] BuildI2S5Frame(ulong sequence, byte sensorId, string adcMpn8, uint vbatMv, int[] signed24Samples)
    {
        const int headerSize = 128;
        const int payloadSize = 256 * 4;
        byte[] frame = new byte[headerSize + payloadSize];
        Span<byte> s = frame;

        "I2S5"u8.CopyTo(s.Slice(0, 4));
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(4, 2), 5);
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(6, 2), headerSize);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(8, 4), 1u); // epoch
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(12, 4), 16000u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(16, 4), 1024000u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(20, 4), 4096000u);
        BinaryPrimitives.WriteUInt64LittleEndian(s.Slice(24, 8), sequence);
        BinaryPrimitives.WriteUInt64LittleEndian(s.Slice(32, 8), sequence * 256ul);
        BinaryPrimitives.WriteInt64LittleEndian(s.Slice(40, 8), 1000L);
        BinaryPrimitives.WriteInt64LittleEndian(s.Slice(48, 8), 1050L);
        BinaryPrimitives.WriteInt64LittleEndian(s.Slice(56, 8), 2000L);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(64, 4), 256u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(68, 4), 0u); // flags
        s[72] = sensorId;
        s[73] = 1;
        s[74] = 0;
        s[75] = 1;
        BinaryPrimitives.WriteInt32LittleEndian(s.Slice(76, 4), sensorId == 2 ? 20000 : 0);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(80, 4), 0u);
        Encoding.ASCII.GetBytes(adcMpn8).AsSpan(0, 8).CopyTo(s.Slice(84, 8));
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(120, 4), vbatMv);

        for (int i = 0; i < 256; i++)
        {
            int dmaWord = (signed24Samples[i] << 8) | 0xA5;
            BinaryPrimitives.WriteInt32LittleEndian(s.Slice(headerSize + (i * 4), 4), dmaWord);
        }

        uint crc = ReferenceCrc32(s.Slice(0, 124), s.Slice(headerSize, payloadSize));
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(124, 4), crc);
        return frame;
    }

    private static byte[] BuildI2S5EndFrame(ulong nextSequence, byte sensorId, string adcMpn8, uint vbatMv)
    {
        const int headerSize = 128;
        byte[] frame = new byte[headerSize];
        Span<byte> s = frame;

        "I2S5"u8.CopyTo(s.Slice(0, 4));
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(4, 2), 5);
        BinaryPrimitives.WriteUInt16LittleEndian(s.Slice(6, 2), headerSize);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(8, 4), 1u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(12, 4), 16000u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(16, 4), 1024000u);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(20, 4), 4096000u);
        BinaryPrimitives.WriteUInt64LittleEndian(s.Slice(24, 8), nextSequence);
        BinaryPrimitives.WriteUInt64LittleEndian(s.Slice(32, 8), nextSequence * 256ul);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(64, 4), 0u); // END has 0 samples
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(68, 4), 2u); // END flag
        s[72] = sensorId;
        s[73] = 1;
        s[74] = 0;
        s[75] = 1;
        Encoding.ASCII.GetBytes(adcMpn8).AsSpan(0, 8).CopyTo(s.Slice(84, 8));
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(120, 4), vbatMv);

        uint crc = ReferenceCrc32(s.Slice(0, 124), ReadOnlySpan<byte>.Empty);
        BinaryPrimitives.WriteUInt32LittleEndian(s.Slice(124, 4), crc);
        return frame;
    }

    // Independent bit-by-bit IEEE 802.3 CRC32 reference implementation (zlib compatible)
    private static uint ReferenceCrc32(ReadOnlySpan<byte> part1, ReadOnlySpan<byte> part2)
    {
        uint crc = 0xFFFFFFFFu;
        crc = UpdateBitwise(crc, part1);
        crc = UpdateBitwise(crc, part2);
        return ~crc;
    }

    private static uint UpdateBitwise(uint crc, ReadOnlySpan<byte> data)
    {
        foreach (byte b in data)
        {
            crc ^= b;
            for (int bit = 0; bit < 8; bit++)
            {
                crc = (crc & 1u) != 0 ? ((crc >> 1) ^ 0xEDB88320u) : (crc >> 1);
            }
        }

        return crc;
    }
}
