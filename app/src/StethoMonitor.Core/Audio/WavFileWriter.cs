using System.Buffers.Binary;
using System.Text;

namespace StethoMonitor.Core.Audio;

/// <summary>
/// Standard 44-byte RIFF PCM16 mono WAV writer and reader using symmetric quantization
/// (<c>x &lt; 0 ? 32768 : 32767</c>, round-to-even, saturated to <c>[-32768, 32767]</c>).
/// </summary>
public static class WavFileWriter
{
    private const int StandardHeaderBytes = 44;
    private const ushort AudioFormatPcm = 1;
    private const ushort MonoChannels = 1;
    private const ushort BitsPerSample16 = 16;

    /// <summary>
    /// Encodes normalized mono samples in <c>[-1.0, 1.0]</c> as a complete RIFF PCM16 mono WAV byte array.
    /// </summary>
    public static byte[] BuildWavBytes(ReadOnlySpan<float> samples, int sampleRateHz)
    {
        if (sampleRateHz <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(sampleRateHz), sampleRateHz, "Sample rate must be positive.");
        }

        int dataBytes = checked(samples.Length * 2);
        byte[] wav = new byte[StandardHeaderBytes + dataBytes];
        Span<byte> span = wav.AsSpan();

        // RIFF header
        "RIFF"u8.CopyTo(span.Slice(0, 4));
        BinaryPrimitives.WriteInt32LittleEndian(span.Slice(4, 4), 36 + dataBytes);
        "WAVE"u8.CopyTo(span.Slice(8, 4));

        // fmt subchunk
        "fmt "u8.CopyTo(span.Slice(12, 4));
        BinaryPrimitives.WriteInt32LittleEndian(span.Slice(16, 4), 16);
        BinaryPrimitives.WriteUInt16LittleEndian(span.Slice(20, 2), AudioFormatPcm);
        BinaryPrimitives.WriteUInt16LittleEndian(span.Slice(22, 2), MonoChannels);
        BinaryPrimitives.WriteInt32LittleEndian(span.Slice(24, 4), sampleRateHz);
        BinaryPrimitives.WriteInt32LittleEndian(span.Slice(28, 4), sampleRateHz * 2); // ByteRate
        BinaryPrimitives.WriteUInt16LittleEndian(span.Slice(32, 2), 2); // BlockAlign
        BinaryPrimitives.WriteUInt16LittleEndian(span.Slice(34, 2), BitsPerSample16);

        // data subchunk
        "data"u8.CopyTo(span.Slice(36, 4));
        BinaryPrimitives.WriteInt32LittleEndian(span.Slice(40, 4), dataBytes);

        // PCM16 payload with symmetric scaling
        for (int i = 0; i < samples.Length; i++)
        {
            float s = samples[i];
            if (float.IsNaN(s))
            {
                s = 0f;
            }
            else if (s > 1.0f)
            {
                s = 1.0f;
            }
            else if (s < -1.0f)
            {
                s = -1.0f;
            }

            double scaled = s < 0f ? s * 32768.0 : s * 32767.0;
            int quantized = (int)Math.Round(scaled, MidpointRounding.ToEven);
            short pcm = (short)Math.Clamp(quantized, short.MinValue, short.MaxValue);
            BinaryPrimitives.WriteInt16LittleEndian(span.Slice(StandardHeaderBytes + (i * 2), 2), pcm);
        }

        return wav;
    }

    /// <summary>
    /// Writes normalized mono samples to a PCM16 WAV file at <paramref name="path"/>.
    /// </summary>
    public static void WriteWavFile(string path, ReadOnlySpan<float> samples, int sampleRateHz)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);

        string? dir = Path.GetDirectoryName(path);
        if (!string.IsNullOrEmpty(dir))
        {
            Directory.CreateDirectory(dir);
        }

        byte[] wavBytes = BuildWavBytes(samples, sampleRateHz);
        File.WriteAllBytes(path, wavBytes);
    }

    /// <summary>
    /// Reads a PCM16 mono RIFF WAV file and returns normalized samples in <c>[-1.0, 1.0]</c> and its sampling rate.
    /// </summary>
    public static (float[] Samples, int SampleRateHz) ReadWavFile(string path)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);

        byte[] bytes = File.ReadAllBytes(path);
        if (bytes.Length < StandardHeaderBytes)
        {
            throw new InvalidDataException("WAV file is shorter than the minimum 44-byte RIFF header.");
        }

        ReadOnlySpan<byte> span = bytes;
        if (!span.Slice(0, 4).SequenceEqual("RIFF"u8) || !span.Slice(8, 4).SequenceEqual("WAVE"u8))
        {
            throw new InvalidDataException("File does not have a valid RIFF/WAVE header.");
        }

        bool hasFmt = false;
        bool hasData = false;
        int sampleRateHz = 0;
        int dataOffset = 0;
        int dataSize = 0;

        int offset = 12;
        while (offset + 8 <= span.Length)
        {
            string chunkId = Encoding.ASCII.GetString(span.Slice(offset, 4));
            int chunkSize = BinaryPrimitives.ReadInt32LittleEndian(span.Slice(offset + 4, 4));
            int chunkDataStart = offset + 8;

            if (chunkSize < 0 || chunkDataStart + chunkSize > span.Length)
            {
                throw new InvalidDataException($"WAV chunk '{chunkId}' length {chunkSize} exceeds file bounds.");
            }

            if (chunkId == "fmt ")
            {
                if (chunkSize < 16)
                {
                    throw new InvalidDataException("WAV 'fmt ' chunk is smaller than 16 bytes.");
                }

                ushort audioFormat = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(chunkDataStart, 2));
                ushort channels = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(chunkDataStart + 2, 2));
                sampleRateHz = BinaryPrimitives.ReadInt32LittleEndian(span.Slice(chunkDataStart + 4, 4));
                ushort bitsPerSample = BinaryPrimitives.ReadUInt16LittleEndian(span.Slice(chunkDataStart + 14, 2));

                if (audioFormat != AudioFormatPcm || channels != MonoChannels || bitsPerSample != BitsPerSample16)
                {
                    throw new NotSupportedException(
                        $"Only PCM16 mono WAV is supported (got format={audioFormat}, channels={channels}, bits={bitsPerSample}).");
                }

                hasFmt = true;
            }
            else if (chunkId == "data")
            {
                dataOffset = chunkDataStart;
                dataSize = chunkSize;
                hasData = true;
                break;
            }

            // RIFF chunks are word-aligned (padded to even size).
            offset = chunkDataStart + chunkSize + (chunkSize & 1);
        }

        if (!hasFmt || !hasData)
        {
            throw new InvalidDataException("WAV file is missing a required 'fmt ' or 'data' chunk.");
        }

        if ((dataSize & 1) != 0)
        {
            throw new InvalidDataException("PCM16 WAV 'data' chunk size must be even.");
        }

        int sampleCount = dataSize / 2;
        float[] samples = new float[sampleCount];
        ReadOnlySpan<byte> payload = span.Slice(dataOffset, dataSize);

        for (int i = 0; i < sampleCount; i++)
        {
            short pcm = BinaryPrimitives.ReadInt16LittleEndian(payload.Slice(i * 2, 2));
            samples[i] = pcm < 0 ? pcm / 32768f : pcm / 32767f;
        }

        return (samples, sampleRateHz);
    }
}
