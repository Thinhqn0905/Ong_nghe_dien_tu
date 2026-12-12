using System.Collections.ObjectModel;
using System.Collections.Specialized;
using System.ComponentModel;

namespace StethoMonitor.Collections;

/// <summary>
/// A high-performance ObservableCollection that supports batch updates
/// to minimize UI thread notifications and layout passes.
/// </summary>
public class BufferedObservableCollection<T> : ObservableCollection<T>
{
  private bool _suppressNotification;

  public BufferedObservableCollection() : base() { }
  public BufferedObservableCollection(IEnumerable<T> collection) : base(collection) { }

  /// <summary>
  /// Adds a range of items to the collection and fires only ONE notification.
  /// </summary>
  public void AddRange(IEnumerable<T> items)
  {
    if (items is null) return;

    _suppressNotification = true;
    try
    {
      foreach (T item in items)
      {
        Items.Add(item);
      }
    }
    finally
    {
      _suppressNotification = false;
    }

    OnPropertyChanged(new PropertyChangedEventArgs(nameof(Count)));
    OnPropertyChanged(new PropertyChangedEventArgs("Item[]"));
    OnCollectionChanged(new NotifyCollectionChangedEventArgs(NotifyCollectionChangedAction.Reset));
  }

  /// <summary>
  /// Replaces current values with a snapshot and sends only ONE reset notification.
  /// </summary>
  public void ReplaceWithSnapshot(IReadOnlyList<T> snapshot, int count)
  {
    ArgumentNullException.ThrowIfNull(snapshot);
    if (count < 0 || count > snapshot.Count)
    {
      throw new ArgumentOutOfRangeException(nameof(count));
    }

    _suppressNotification = true;
    try
    {
      Items.Clear();
      for (int i = 0; i < count; i++)
      {
        Items.Add(snapshot[i]);
      }
    }
    finally
    {
      _suppressNotification = false;
    }

    OnPropertyChanged(new PropertyChangedEventArgs(nameof(Count)));
    OnPropertyChanged(new PropertyChangedEventArgs("Item[]"));
    OnCollectionChanged(new NotifyCollectionChangedEventArgs(NotifyCollectionChangedAction.Reset));
  }

  /// <summary>
  /// Removes a range of items and fires only ONE notification.
  /// </summary>
  public void RemoveRange(int index, int count)
  {
    _suppressNotification = true;
    try
    {
      for (int i = 0; i < count; i++)
      {
        if (Items.Count > index)
        {
          Items.RemoveAt(index);
        }
      }
    }
    finally
    {
      _suppressNotification = false;
    }

    OnPropertyChanged(new PropertyChangedEventArgs(nameof(Count)));
    OnPropertyChanged(new PropertyChangedEventArgs("Item[]"));
    OnCollectionChanged(new NotifyCollectionChangedEventArgs(NotifyCollectionChangedAction.Reset));
  }

  protected override void OnCollectionChanged(NotifyCollectionChangedEventArgs e)
  {
    if (!_suppressNotification)
    {
      base.OnCollectionChanged(e);
    }
  }

  protected override void OnPropertyChanged(PropertyChangedEventArgs e)
  {
    if (!_suppressNotification)
    {
      base.OnPropertyChanged(e);
    }
  }
}
