"""
BBQ Queue - Bitmap-based Priority Queue with FIFO ordering.

This module implements the main BBQQueue class that combines
bucket storage with hierarchical bitmap indexing.

Optimizations:
- Lazy bucket allocation (create deques only when needed)
- Reduced memory footprint for sparse priority usage
- Optimized index operations
"""

from collections import deque
from typing import Any, Tuple, Optional, List, Dict
from .index import HFFSIndex


class EmptyQueueError(Exception):
    """Raised when attempting to dequeue from an empty queue."""
    pass


class BBQQueue:
    """
    Bitmap-based Priority Queue with FIFO ordering within priorities.
    
    This queue uses a hierarchical bitmap index for O(D) priority lookup
    and maintains FIFO ordering for items with the same priority.
    
    Args:
        w: Branching factor of the index tree (default: 64)
        D: Depth of the index tree (default: 2)
        lazy_buckets: If True, create buckets only when needed (default: True)
        
    The total number of priority levels is P = w^D.
    Priorities are integers in the range [0, P-1].
    
    Example:
        >>> q = BBQQueue(w=64, D=2)  # 4096 priorities
        >>> q.enqueue("task1", priority=100)
        >>> q.enqueue("task2", priority=50)
        >>> q.dequeue_max()  # Returns ("task1", 100)
        >>> q.dequeue_max()  # Returns ("task2", 50)
    """
    
    __slots__ = ('w', 'D', 'P', 'index', '_buckets', '_lazy_buckets', '_size')
    
    def __init__(self, w: int = 64, D: int = 2, lazy_buckets: bool = True):
        self.w = w
        self.D = D
        self.P = w ** D  # Total priority levels
        
        # Index for fast priority lookup
        self.index = HFFSIndex(w, D)
        
        # Lazy bucket allocation for memory efficiency
        self._lazy_buckets = lazy_buckets
        
        if lazy_buckets:
            # Sparse storage: only create buckets when needed
            self._buckets: Dict[int, deque] = {}
        else:
            # Pre-allocate all buckets (original behavior)
            self._buckets: List[deque] = [deque() for _ in range(self.P)]
        
        # Total item count
        self._size = 0
    
    @property
    def buckets(self):
        """Property for backward compatibility with tests."""
        if self._lazy_buckets:
            # Return a list-like view for compatibility
            return _LazyBucketView(self._buckets, self.P)
        return self._buckets
    
    def _get_bucket(self, priority: int) -> deque:
        """Get or create bucket for a priority."""
        if self._lazy_buckets:
            if priority not in self._buckets:
                self._buckets[priority] = deque()
            return self._buckets[priority]
        return self._buckets[priority]
    
    def _bucket_len(self, priority: int) -> int:
        """Get length of bucket without creating it."""
        if self._lazy_buckets:
            bucket = self._buckets.get(priority)
            return len(bucket) if bucket else 0
        return len(self._buckets[priority])
    
    def enqueue(self, item: Any, priority: int) -> None:
        """
        Add an item to the queue with the given priority.
        
        Args:
            item: The item to enqueue
            priority: Priority level (0 to P-1, higher = more urgent)
            
        Raises:
            ValueError: If priority is out of range
        """
        if not 0 <= priority < self.P:
            raise ValueError(f"Priority {priority} out of range [0, {self.P-1}]")
        
        was_empty = self._bucket_len(priority) == 0
        bucket = self._get_bucket(priority)
        
        # If bucket was empty, mark it as non-empty in the index
        if was_empty:
            self.index.mark_nonempty(priority)
        
        # Add to front of deque (FIFO: first in at front, first out from back)
        bucket.appendleft(item)
        self._size += 1
    
    def dequeue_max(self) -> Tuple[Any, int]:
        """
        Remove and return the item with the highest priority.
        
        Among items with the same priority, returns the oldest (FIFO).
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            EmptyQueueError: If the queue is empty
        """
        if self._size == 0:
            raise EmptyQueueError("Cannot dequeue from empty queue")
        
        # Find the maximum non-empty priority
        priority = self.index.find_max_priority()
        bucket = self._get_bucket(priority)
        
        # Remove from back of deque (oldest item)
        item = bucket.pop()
        self._size -= 1
        
        # If bucket is now empty, mark it in the index and optionally remove
        if len(bucket) == 0:
            self.index.mark_empty(priority)
            if self._lazy_buckets:
                del self._buckets[priority]  # Free memory
        
        return (item, priority)
    
    def dequeue_min(self) -> Tuple[Any, int]:
        """
        Remove and return the item with the lowest priority.
        
        Among items with the same priority, returns the oldest (FIFO).
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            EmptyQueueError: If the queue is empty
        """
        if self._size == 0:
            raise EmptyQueueError("Cannot dequeue from empty queue")
        
        # Find the minimum non-empty priority
        priority = self.index.find_min_priority()
        bucket = self._get_bucket(priority)
        
        # Remove from back of deque (oldest item)
        item = bucket.pop()
        self._size -= 1
        
        # If bucket is now empty, mark it in the index and optionally remove
        if len(bucket) == 0:
            self.index.mark_empty(priority)
            if self._lazy_buckets:
                del self._buckets[priority]  # Free memory
        
        return (item, priority)
    
    def peek_max(self) -> Tuple[Any, int]:
        """
        Return the item with the highest priority without removing it.
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            EmptyQueueError: If the queue is empty
        """
        if self._size == 0:
            raise EmptyQueueError("Cannot peek empty queue")
        
        priority = self.index.find_max_priority()
        bucket = self._get_bucket(priority)
        item = bucket[-1]  # Peek at rightmost (oldest)
        return (item, priority)
    
    def peek_min(self) -> Tuple[Any, int]:
        """
        Return the item with the lowest priority without removing it.
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            EmptyQueueError: If the queue is empty
        """
        if self._size == 0:
            raise EmptyQueueError("Cannot peek empty queue")
        
        priority = self.index.find_min_priority()
        bucket = self._get_bucket(priority)
        item = bucket[-1]  # Peek at rightmost (oldest)
        return (item, priority)
    
    def __len__(self) -> int:
        """Return the number of items in the queue."""
        return self._size
    
    def is_empty(self) -> bool:
        """Return True if the queue is empty."""
        return self._size == 0
    
    def memory_usage(self) -> dict:
        """Return memory usage statistics."""
        if self._lazy_buckets:
            active_buckets = len(self._buckets)
            total_items = sum(len(b) for b in self._buckets.values())
        else:
            active_buckets = sum(1 for b in self._buckets if len(b) > 0)
            total_items = sum(len(b) for b in self._buckets)
        
        return {
            'total_priorities': self.P,
            'active_buckets': active_buckets,
            'total_items': total_items,
            'lazy_mode': self._lazy_buckets,
            'memory_savings_pct': (1 - active_buckets / self.P) * 100 if self.P > 0 else 0
        }
    
    def check_invariants(self) -> bool:
        """
        Verify queue invariants.
        
        Returns:
            True if all invariants hold
            
        Raises:
            AssertionError: If any invariant is violated
        """
        # Check index invariants
        self.index.check_invariants()
        
        # Check size consistency
        if self._lazy_buckets:
            actual_size = sum(len(b) for b in self._buckets.values())
        else:
            actual_size = sum(len(b) for b in self._buckets)
        assert self._size == actual_size, f"Size mismatch: {self._size} != {actual_size}"
        
        return True
    
    def debug_str(self) -> str:
        """Return a debug string representation."""
        lines = [f"BBQQueue(w={self.w}, D={self.D}, size={self._size}, lazy={self._lazy_buckets})"]
        lines.append("Non-empty buckets:")
        
        if self._lazy_buckets:
            for p in sorted(self._buckets.keys()):
                if len(self._buckets[p]) > 0:
                    lines.append(f"  Priority {p}: {list(self._buckets[p])}")
        else:
            for p in range(self.P):
                if len(self._buckets[p]) > 0:
                    lines.append(f"  Priority {p}: {list(self._buckets[p])}")
        
        lines.append(self.index.debug_str())
        return "\n".join(lines)


class _LazyBucketView:
    """
    Provides list-like access to lazy buckets for backward compatibility.
    """
    __slots__ = ('_buckets', '_P')
    
    def __init__(self, buckets: Dict[int, deque], P: int):
        self._buckets = buckets
        self._P = P
    
    def __getitem__(self, priority: int) -> deque:
        if priority not in self._buckets:
            self._buckets[priority] = deque()
        return self._buckets[priority]
    
    def __len__(self) -> int:
        return self._P
    
    def __iter__(self):
        for i in range(self._P):
            yield self._buckets.get(i, deque())
