"""
Baseline Priority Queue implementation for correctness testing and benchmarking.

This module provides a simple heap-based priority queue that maintains
FIFO ordering within each priority level, serving as a reference
implementation for testing BBQQueue.
"""

from collections import deque
from typing import Any, Tuple, Set, Optional
import heapq


class BaselinePQ:
    """
    Baseline Priority Queue using a heap of active priorities.
    
    Maintains per-priority deques for FIFO ordering and uses a heap
    to track active (non-empty) priorities with lazy cleanup.
    
    This implementation is used for:
    1. Correctness testing - comparing outputs with BBQQueue
    2. Benchmarking - measuring performance differences
    
    Args:
        max_priority: Maximum priority value (default: 4096)
    """
    
    def __init__(self, max_priority: int = 4096):
        self.max_priority = max_priority
        
        # Per-priority deques for FIFO ordering
        self.buckets: dict[int, deque] = {}
        
        # Max-heap of active priorities (stored as negatives for max behavior)
        self._max_heap: list = []
        
        # Min-heap of active priorities
        self._min_heap: list = []
        
        # Set of truly active priorities (for lazy cleanup)
        self._active: Set[int] = set()
        
        # Total item count
        self._size = 0
    
    def enqueue(self, item: Any, priority: int) -> None:
        """
        Add an item to the queue with the given priority.
        
        Args:
            item: The item to enqueue
            priority: Priority level (higher = more urgent)
            
        Raises:
            ValueError: If priority is out of range
        """
        if not 0 <= priority < self.max_priority:
            raise ValueError(f"Priority {priority} out of range [0, {self.max_priority-1}]")
        
        # Create bucket if needed
        if priority not in self.buckets:
            self.buckets[priority] = deque()
        
        bucket = self.buckets[priority]
        
        # If bucket was empty, add to heaps
        if len(bucket) == 0:
            self._active.add(priority)
            heapq.heappush(self._max_heap, -priority)  # Negate for max behavior
            heapq.heappush(self._min_heap, priority)
        
        # Add to front of deque (FIFO)
        bucket.appendleft(item)
        self._size += 1
    
    def _cleanup_max_heap(self) -> None:
        """Remove inactive priorities from top of max heap."""
        while self._max_heap and (-self._max_heap[0]) not in self._active:
            heapq.heappop(self._max_heap)
    
    def _cleanup_min_heap(self) -> None:
        """Remove inactive priorities from top of min heap."""
        while self._min_heap and self._min_heap[0] not in self._active:
            heapq.heappop(self._min_heap)
    
    def dequeue_max(self) -> Tuple[Any, int]:
        """
        Remove and return the item with the highest priority.
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            ValueError: If the queue is empty
        """
        if self._size == 0:
            raise ValueError("Cannot dequeue from empty queue")
        
        # Clean up stale entries
        self._cleanup_max_heap()
        
        # Get max priority
        priority = -self._max_heap[0]
        bucket = self.buckets[priority]
        
        # Remove oldest item (from back of deque)
        item = bucket.pop()
        self._size -= 1
        
        # If bucket is now empty, mark as inactive
        if len(bucket) == 0:
            self._active.discard(priority)
            # Lazy cleanup - don't remove from heap here
        
        return (item, priority)
    
    def dequeue_min(self) -> Tuple[Any, int]:
        """
        Remove and return the item with the lowest priority.
        
        Returns:
            Tuple of (item, priority)
            
        Raises:
            ValueError: If the queue is empty
        """
        if self._size == 0:
            raise ValueError("Cannot dequeue from empty queue")
        
        # Clean up stale entries
        self._cleanup_min_heap()
        
        # Get min priority
        priority = self._min_heap[0]
        bucket = self.buckets[priority]
        
        # Remove oldest item (from back of deque)
        item = bucket.pop()
        self._size -= 1
        
        # If bucket is now empty, mark as inactive
        if len(bucket) == 0:
            self._active.discard(priority)
        
        return (item, priority)
    
    def peek_max(self) -> Tuple[Any, int]:
        """Return the item with the highest priority without removing it."""
        if self._size == 0:
            raise ValueError("Cannot peek empty queue")
        
        self._cleanup_max_heap()
        priority = -self._max_heap[0]
        item = self.buckets[priority][-1]
        return (item, priority)
    
    def peek_min(self) -> Tuple[Any, int]:
        """Return the item with the lowest priority without removing it."""
        if self._size == 0:
            raise ValueError("Cannot peek empty queue")
        
        self._cleanup_min_heap()
        priority = self._min_heap[0]
        item = self.buckets[priority][-1]
        return (item, priority)
    
    def __len__(self) -> int:
        """Return the number of items in the queue."""
        return self._size
    
    def is_empty(self) -> bool:
        """Return True if the queue is empty."""
        return self._size == 0
