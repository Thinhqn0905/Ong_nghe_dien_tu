using System.Buffers.Binary;
using System.Text;
using StethoMonitor.Core.Audio;
using Xunit;

namespace StethoMonitor.Tests;

public sealed class WavFileWriterTests
{
    [Theory]
    [InlineData(16000)]
    [InlineData(8000)]
    public void WriteAndReadWavFile_PreservesHeaderAndSamples(int sampleRateHz)
    {
        float[] original = new float[1024];
        original[0] = -1.0f;
        original[1] = 1.0f;
        original[2] = 0.0f;
        for (int i = 3; i < original.Length; i++)
        {
            original[i] = 0.75f * MathF.Sin(2f * MathF.PI * 150f * i / sampleRateHz);
        }

        byte[] wavBytes = WavFileWriter.BuildWavBytes(original, sampleRateHz);

        // Verify 44-byte RIFF PCM16 mono header
        Assert.Equal(44 + (original.Length * 2), wavBytes.Length);
        Assert.Equal("RIFF", Encoding.ASCII.GetString(wavBytes, 0, 4));
        Assert.Equal(36 + (original.Length * 2), BinaryPrimitives.ReadInt32LittleEndian(wavBytes.AsSpan(4, 4)));
        Assert.Equal("WAVE", Encoding.ASCII.GetString(wavBytes, 8, 4));
        Assert.Equal("fmt ", Encoding.ASCII.GetString(wavBytes, 12, 4));
        Assert.Equal(16, BinaryPrimitives.ReadInt32LittleEndian(wavBytes.AsSpan(16, 4)));
        Assert.Equal(1, BinaryPrimitives.ReadUInt16LittleEndian(wavBytes.AsSpan(20, 2))); // PCM
        Assert.Equal(1, BinaryPrimitives.ReadUInt16LittleEndian(wavBytes.AsSpan(22, 2))); // Mono
        Assert.Equal(sampleRateHz, BinaryPrimitives.ReadInt32LittleEndian(wavBytes.AsSpan(24, 4)));
        Assert.Equal(sampleRateHz * 2, BinaryPrimitives.ReadInt32LittleEndian(wavBytes.AsSpan(28, 4)));
        Assert.Equal(2, BinaryPrimitives.ReadUInt16LittleEndian(wavBytes.AsSpan(32, 2)));
        Assert.Equal(16, BinaryPrimitives.ReadUInt16LittleEndian(wavBytes.AsSpan(34, 2)));
        Assert.Equal("data", Encoding.ASCII.GetString(wavBytes, 36, 4));
        Assert.Equal(original.Length * 2, BinaryPrimitives.ReadInt32LittleEndian(wavBytes.AsSpan(40, 4)));

        // Verify symmetric scaling extremes in raw PCM16 payload
        Assert.Equal(short.MinValue, BinaryPrimitives.ReadInt16LittleEndian(wavBytes.AsSpan(44, 2)));
        Assert.Equal(short.MaxValue, BinaryPrimitives.ReadInt16LittleEndian(wavBytes.AsSpan(46, 2)));
        Assert.Equal((short)0, BinaryPrimitives.ReadInt16LittleEndian(wavBytes.AsSpan(48, 2)));

        string tempPath = Path.Combine(Path.GetTempPath(), $"stetho_test_{Guid.NewGuid():N}.wav");
        try
        {
            WavFileWriter.WriteWavFile(tempPath, original, sampleRateHz);
            (float[] decoded, int readFs) = WavFileWriter.ReadWavFile(tempPath);

            Assert.Equal(sampleRateHz, readFs);
            Assert.Equal(original.Length, decoded.Length);
            Assert.Equal(-1.0f, decoded[0]);
            Assert.Equal(1.0f, decoded[1]);
            Assert.Equal(0.0f, decoded[2]);

            for (int i = 0; i < original.Length; i++)
            {
                Assert.True(
                    MathF.Abs(original[i] - decoded[i]) < 1e-4f,
                    $"Sample mismatch at index {i}: expected {original[i]}, got {decoded[i]}.");
            }
        }
        finally
        {
            if (File.Exists(tempPath))
            {
                File.Delete(tempPath);
            }
        }
    }
}
