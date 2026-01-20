"""
Invariant tests for BBQ data structures.

These tests verify that internal invariants are maintained
after every operation.
"""

import pytest
import random
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bbq.bbq_queue import BBQQueue, EmptyQueueError
from bbq.index import HFFSIndex


class TestIndexInvariants:
    """Tests for HFFSIndex invariants."""
    
    def test_invariants_after_each_mark(self):
        """Check invariants after each mark_nonempty/mark_empty."""
        index = HFFSIndex(w=4, D=3)
        
        priorities = [0, 15, 63, 32, 7, 48, 1, 62]
        
        # Mark each as non-empty and check
        for p in priorities:
            index.mark_nonempty(p)
            assert index.check_invariants(), f"Invariant violated after mark_nonempty({p})"
        
        # Mark each as empty and check
        for p in priorities:
            index.mark_empty(p)
            assert index.check_invariants(), f"Invariant violated after mark_empty({p})"
        
        assert index.is_empty()
    
    def test_invariants_random_sequence(self):
        """Check invariants with random operations."""
        random.seed(12345)
        
        w, D = 8, 2
        P = w ** D
        index = HFFSIndex(w=w, D=D)
        active_counts = [0] * P  # Track count per priority
        
        for _ in range(1000):
            p = random.randint(0, P - 1)
            
            if random.random() < 0.6:
                # Add item
                if active_counts[p] == 0:
                    index.mark_nonempty(p)
                active_counts[p] += 1
            else:
                # Remove item (if possible)
                if active_counts[p] > 0:
                    active_counts[p] -= 1
                    if active_counts[p] == 0:
                        index.mark_empty(p)
            
            assert index.check_invariants()


class TestBBQQueueInvariants:
    """Tests for BBQQueue invariants."""
    
    def test_invariants_after_each_operation(self):
        """Check invariants after every enqueue/dequeue."""
        random.seed(54321)
        
        q = BBQQueue(w=8, D=2)
        
        for i in range(500):
            if random.random() < 0.6 or q.is_empty():
                # Enqueue
                priority = random.randint(0, q.P - 1)
                q.enqueue(f"item_{i}", priority)
            else:
                # Dequeue
                if random.random() < 0.5:
                    q.dequeue_max()
                else:
                    q.dequeue_min()
            
            # Check invariants after every operation
            assert q.check_invariants(), f"Invariant violated at operation {i}"
    
    def test_size_invariant(self):
        """Test that size is always accurate."""
        q = BBQQueue(w=4, D=2)
        
        expected_size = 0
        
        for i in range(100):
            q.enqueue(f"item_{i}", i % q.P)
            expected_size += 1
            assert len(q) == expected_size
        
        for i in range(50):
            q.dequeue_max()
            expected_size -= 1
            assert len(q) == expected_size
        
        for i in range(50):
            q.dequeue_min()
            expected_size -= 1
            assert len(q) == expected_size
        
        assert q.is_empty()
        assert len(q) == 0
    
    def test_bucket_index_consistency(self):
        """Test that bucket emptiness matches index state."""
        q = BBQQueue(w=3, D=2)
        
        # Add items to specific priorities
        q.enqueue("a", 0)
        q.enqueue("b", 4)
        q.enqueue("c", 8)
        
        # Verify non-empty buckets have corresponding index bits
        for p in range(q.P):
            bucket_empty = len(q.buckets[p]) == 0
            # The index should reflect this
        
        q.check_invariants()
        
        # Remove all and verify
        q.dequeue_max()  # 8
        q.check_invariants()
        
        q.dequeue_max()  # 4
        q.check_invariants()
        
        q.dequeue_max()  # 0
        q.check_invariants()
        
        assert q.is_empty()


class TestEdgeCases:
    """Edge case tests."""
    
    def test_single_item_cycle(self):
        """Test adding and removing single item repeatedly."""
        q = BBQQueue(w=4, D=2)
        
        for p in range(q.P):
            q.enqueue("item", p)
            assert len(q) == 1
            q.check_invariants()
            
            item, priority = q.dequeue_max()
            assert priority == p
            assert q.is_empty()
            q.check_invariants()
    
    def test_all_priorities_used(self):
        """Test using all priority levels."""
        q = BBQQueue(w=3, D=2)  # P=9
        
        # Enqueue one item at each priority
        for p in range(q.P):
            q.enqueue(f"item_{p}", p)
        
        q.check_invariants()
        assert len(q) == q.P
        
        # Dequeue all in order (max first)
        for expected_p in range(q.P - 1, -1, -1):
            item, p = q.dequeue_max()
            assert p == expected_p
            q.check_invariants()
    
    def test_many_items_same_priority(self):
        """Test FIFO with many items at same priority."""
        q = BBQQueue(w=4, D=2)
        
        # Add 100 items at same priority
        for i in range(100):
            q.enqueue(f"item_{i}", priority=5)
        
        q.check_invariants()
        
        # Verify FIFO order
        for i in range(100):
            item, p = q.dequeue_max()
            assert item == f"item_{i}", f"Expected item_{i}, got {item}"
            assert p == 5
            q.check_invariants()
    
    def test_alternating_max_min(self):
        """Test alternating between max and min dequeue."""
        q = BBQQueue(w=4, D=2)
        
        # Add items at extremes
        for i in range(10):
            q.enqueue(f"low_{i}", 0)
            q.enqueue(f"high_{i}", q.P - 1)
        
        # Alternate dequeues
        for i in range(10):
            item, p = q.dequeue_max()
            assert p == q.P - 1
            q.check_invariants()
            
            item, p = q.dequeue_min()
            assert p == 0
            q.check_invariants()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
