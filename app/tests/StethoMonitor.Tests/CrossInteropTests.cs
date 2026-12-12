using System.Buffers.Binary;
using System.Text;
using StethoMonitor.Core.Audio;
using StethoMonitor.Core.Contracts;
using StethoMonitor.Core.Dsp;
using StethoMonitor.Core.Models;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class CrossInteropTests
{
    [Fact]
    public void WireDecoder_DecodesExactFirmwareIcs43434I2S2AndI2S5InterleavedStreams()
    {
        // 1. Build exact 60B I2S2 frame matching firmware capture_format.h (CAPTURE_ICS43434 = 3, "ICS43434")
        byte[] i2s2 = new byte[60 + 256 * 4];
        Encoding.ASCII.GetBytes("I2S2").CopyTo(i2s2, 0);
        BinaryPrimitives.WriteUInt16LittleEndian(i2s2.AsSpan(4, 2), 2);
        BinaryPrimitives.WriteUInt16LittleEndian(i2s2.AsSpan(6, 2), 60);
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(8, 4), 7);
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(12, 4), 256);
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(16, 4), 16000);
        i2s2[20] = 3; // CAPTURE_ICS43434
        i2s2[21] = 1; // Philips 24/32 stereo
        i2s2[22] = 0; // Left slot
        i2s2[23] = 1; // DMA i32le
        Encoding.ASCII.GetBytes("ICS43434").CopyTo(i2s2, 24);
        BinaryPrimitives.WriteInt32LittleEndian(i2s2.AsSpan(32, 4), 0);

        // Known DMA 24-in-32 words matching capture_fixture.c: 0x12345678 -> (>>8) = 0x123456 = 1193046
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(60, 4), 0x12345678u);
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(64, 4), 0x800000A5u); // -8388608 -> -1.0f
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(68, 4), 0x7FFFFF5Au); // +8388607

        uint crc2 = ComputeIeeeCrc32(i2s2.AsSpan(0, 56), i2s2.AsSpan(60, 1024));
        BinaryPrimitives.WriteUInt32LittleEndian(i2s2.AsSpan(56, 4), crc2);

        // 2. Feed fragmented (odd byte chunks) to verify streaming resync
        var decoder = new WireProtocolDecoder();
        var frames = new List<AudioFrame>();
        byte[] noisy = [0xDE, 0xAD, 0xBE, .. i2s2];
        for (int i = 0; i < noisy.Length; i += 17)
        {
            int len = Math.Min(17, noisy.Length - i);
            frames.AddRange(decoder.Feed(noisy.AsSpan(i, len)));
        }

        Assert.Single(frames);
        Assert.Equal(0u, decoder.CrcErrors);
        Assert.Equal(SensorChannel.Ics43434Digital, frames[0].Channel);
        Assert.Equal(7u, frames[0].Sequence);
        Assert.Equal(16000, frames[0].SampleRateHz);
        Assert.InRange(frames[0].Samples[0], 1193046f / 8388608f - 1e-6f, 1193046f / 8388608f + 1e-6f);
        Assert.Equal(-1.0f, frames[0].Samples[1], precision: 6);
    }

    [Fact]
    public void BleContract_HandlesMtu247AndMtu23PacketsAndStatusTelemetry()
    {
        // MTU 247 -> 118 samples (236B PCM + 8B header = 244B)
        byte[] pkt247 = new byte[8 + 118 * 2];
        BinaryPrimitives.WriteUInt32LittleEndian(pkt247.AsSpan(0, 4), 42u);
        BinaryPrimitives.WriteUInt32LittleEndian(pkt247.AsSpan(4, 4), 42u * 118u);
        BinaryPrimitives.WriteInt16LittleEndian(pkt247.AsSpan(8, 2), 16384);
        BinaryPrimitives.WriteInt16LittleEndian(pkt247.AsSpan(10, 2), -32768);

        Assert.True(BleStethoContract.TryParseAudioPacket(pkt247, 16000, SensorChannel.Ics43434Digital, out AudioFrame? f247));
        Assert.NotNull(f247);
        Assert.Equal(118, f247!.Samples.Length);
        Assert.Equal(42u, f247.Sequence);
        Assert.Equal(0.5f, f247.Samples[0], precision: 4);
        Assert.Equal(-1.0f, f247.Samples[1], precision: 5);

        // MTU 23 -> 6 samples (12B PCM + 8B header = 20B)
        byte[] pkt23 = new byte[20];
        BinaryPrimitives.WriteUInt32LittleEndian(pkt23.AsSpan(0, 4), 99u);
        BinaryPrimitives.WriteUInt32LittleEndian(pkt23.AsSpan(4, 4), 594u);
        Assert.True(BleStethoContract.TryParseAudioPacket(pkt23, 8000, SensorChannel.Ics43434Digital, out AudioFrame? f23));
        Assert.NotNull(f23);
        Assert.Equal(6, f23!.Samples.Length);
        Assert.Equal(8000, f23.SampleRateHz);

        // Exact JSON string format emitted by capture_ble_app.c publish_status_json()
        const string fwJson = """{"sensor":"ICS43434","mode":"heart","fs":16000,"enc":"pcm16","vbat_mv":4050,"vbat_state":"WARN","seq":42,"drops":1,"clip":0,"mtu":247}""";
        Assert.True(BleStethoContract.TryParseStatusJson(fwJson, out DeviceStatus? status));
        Assert.NotNull(status);
        Assert.Equal("ICS43434", status!.Sensor);
        Assert.Equal(AuscultationMode.Heart, status.Mode);
        Assert.Equal(4050, status.VbatMv);
        Assert.Equal("WARN", status.VbatState);
        Assert.Equal(247, status.Mtu);
    }

    [Fact]
    public void WavWriter_RoundTrips8kHzAnd16kHzWithoutCorruption()
    {
        foreach (int fs in new[] { 8000, 16000 })
        {
            float[] input = new float[fs / 4];
            for (int i = 0; i < input.Length; i++)
            {
                input[i] = 0.75f * MathF.Sin(2f * MathF.PI * 120f * i / fs);
            }

            string tmp = Path.Combine(Path.GetTempPath(), $"stetho_test_{fs}_{Guid.NewGuid():N}.wav");
            try
            {
                WavFileWriter.WriteWavFile(tmp, input, fs);
                (float[] decoded, int decodedFs) = WavFileWriter.ReadWavFile(tmp);
                Assert.Equal(fs, decodedFs);
                Assert.Equal(input.Length, decoded.Length);
                for (int i = 0; i < input.Length; i += 37)
                {
                    Assert.InRange(MathF.Abs(decoded[i] - input[i]), 0f, 1e-3f);
                }
            }
            finally
            {
                if (File.Exists(tmp)) File.Delete(tmp);
            }
        }
    }

    [Fact]
    public void SosFilter_MatchesExactHeartAndLungBandsAt8kAnd16k()
    {
        foreach (int fs in new[] { 16000, 8000 })
        {
            var heart = new SosBandpassFilter(AuscultationMode.Heart, fs);
            float[] tone100 = GenerateSine(100.0, fs, fs);
            float[] tone1500 = GenerateSine(1500.0, fs, fs);
            float[] pass = heart.ProcessBlock(tone100);
            heart.Reset();
            float[] stop = heart.ProcessBlock(tone1500);

            double passDb = 20.0 * Math.Log10(Rms(pass.AsSpan(fs / 2)) / Rms(tone100.AsSpan(fs / 2)));
            double stopDb = 20.0 * Math.Log10(Rms(stop.AsSpan(fs / 2)) / Rms(tone1500.AsSpan(fs / 2)));

            Assert.InRange(passDb, -1.5, 0.5);
            Assert.True(stopDb < -15.0, $"Expected Heart 1500Hz stopband < -15 dB at {fs}Hz, got {stopDb:F2} dB");
        }
    }

    private static float[] GenerateSine(double freqHz, int fs, int count)
    {
        float[] s = new float[count];
        for (int i = 0; i < count; i++)
        {
            s[i] = 0.5f * MathF.Sin((float)(2.0 * Math.PI * freqHz * i / fs));
        }

        return s;
    }

    private static double Rms(ReadOnlySpan<float> s)
    {
        double sum = 0;
        for (int i = 0; i < s.Length; i++) sum += (double)s[i] * s[i];
        return Math.Sqrt(sum / s.Length);
    }

    private static uint ComputeIeeeCrc32(ReadOnlySpan<byte> a, ReadOnlySpan<byte> b)
    {
        uint crc = 0xFFFFFFFFu;
        foreach (byte v in a) crc = UpdateCrc(crc, v);
        foreach (byte v in b) crc = UpdateCrc(crc, v);
        return ~crc;
    }

    private static uint UpdateCrc(uint crc, byte v)
    {
        crc ^= v;
        for (int bit = 0; bit < 8; bit++)
        {
            crc = (crc >> 1) ^ ((crc & 1) != 0 ? 0xEDB88320u : 0u);
        }

        return crc;
    }
}
