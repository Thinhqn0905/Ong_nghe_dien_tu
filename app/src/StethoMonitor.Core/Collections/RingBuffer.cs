namespace StethoMonitor.Core.Collections;

/// <summary>
/// Thread-safe circular float buffer with zero-allocation <see cref="Write"/> and <see cref="CopyLatest"/> operations.
/// Designed for real-time audio producer threads feeding 60 fps waveform/spectrum UI consumers.
/// </summary>
public sealed class RingBuffer
{
    private readonly float[] _buffer;
    private readonly object _sync = new();
    private int _writeIndex;
    private int _count;

    /// <summary>
    /// Initializes a new ring buffer with the specified fixed sample capacity.
    /// </summary>
    /// <param name="capacity">Maximum number of samples retained in the buffer.</param>
    /// <exception cref="ArgumentOutOfRangeException">Thrown when <paramref name="capacity"/> is less than or equal to zero.</exception>
    public RingBuffer(int capacity)
    {
        if (capacity <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(capacity), capacity, "Capacity must be positive.");
        }

        _buffer = new float[capacity];
    }

    /// <summary>Gets the maximum number of samples the ring buffer can hold.</summary>
    public int Capacity => _buffer.Length;

    /// <summary>Gets the current number of valid samples stored in the ring buffer.</summary>
    public int Count
    {
        get
        {
            lock (_sync)
            {
                return _count;
            }
        }
    }

    /// <summary>
    /// Appends samples into the circular buffer, overwriting the oldest samples when full.
    /// </summary>
    /// <param name="samples">Input samples in chronological order.</param>
    public void Write(ReadOnlySpan<float> samples)
    {
        if (samples.IsEmpty)
        {
            return;
        }

        lock (_sync)
        {
            int capacity = _buffer.Length;
            if (samples.Length >= capacity)
            {
                samples.Slice(samples.Length - capacity, capacity).CopyTo(_buffer);
                _writeIndex = 0;
                _count = capacity;
                return;
            }

            int firstChunk = Math.Min(samples.Length, capacity - _writeIndex);
            samples.Slice(0, firstChunk).CopyTo(_buffer.AsSpan(_writeIndex, firstChunk));

            int remaining = samples.Length - firstChunk;
            if (remaining > 0)
            {
                samples.Slice(firstChunk, remaining).CopyTo(_buffer.AsSpan(0, remaining));
            }

            _writeIndex = (_writeIndex + samples.Length) % capacity;
            _count = Math.Min(capacity, _count + samples.Length);
        }
    }

    /// <summary>
    /// Copies up to <paramref name="destination"/>.Length of the most recent samples
    /// in chronological order (oldest-to-newest of the copied window).
    /// </summary>
    /// <param name="destination">Target span receiving the copied samples.</param>
    /// <returns>The number of samples actually copied.</returns>
    public int CopyLatest(Span<float> destination)
    {
        if (destination.IsEmpty)
        {
            return 0;
        }

        lock (_sync)
        {
            int toCopy = Math.Min(destination.Length, _count);
            if (toCopy == 0)
            {
                return 0;
            }

            int capacity = _buffer.Length;
            int start = _writeIndex - toCopy;
            if (start < 0)
            {
                start += capacity;
            }

            int firstChunk = Math.Min(toCopy, capacity - start);
            _buffer.AsSpan(start, firstChunk).CopyTo(destination.Slice(0, firstChunk));

            int remaining = toCopy - firstChunk;
            if (remaining > 0)
            {
                _buffer.AsSpan(0, remaining).CopyTo(destination.Slice(firstChunk, remaining));
            }

            return toCopy;
        }
    }

    /// <summary>
    /// Clears all stored samples from the buffer.
    /// </summary>
    public void Clear()
    {
        lock (_sync)
        {
            Array.Clear(_buffer);
            _writeIndex = 0;
            _count = 0;
        }
    }
}
