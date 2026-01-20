"""
Test small/deterministic cases for BBQ components.
"""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bbq.bitops import mssb_index, lssb_index, set_bit, clear_bit, check_bit
from bbq.index import HFFSIndex
from bbq.bbq_queue import BBQQueue, EmptyQueueError


class TestBitops:
    """Tests for bitops.py functions."""
    
    def test_mssb_index_single_bit(self):
        """Test MSSB for powers of 2."""
        assert mssb_index(1) == 0    # 0b1
        assert mssb_index(2) == 1    # 0b10
        assert mssb_index(4) == 2    # 0b100
        assert mssb_index(8) == 3    # 0b1000
        assert mssb_index(16) == 4   # 0b10000
        assert mssb_index(64) == 6   # 0b1000000
    
    def test_mssb_index_multiple_bits(self):
        """Test MSSB for numbers with multiple bits set."""
        assert mssb_index(3) == 1    # 0b11
        assert mssb_index(7) == 2    # 0b111
        assert mssb_index(5) == 2    # 0b101
        assert mssb_index(15) == 3   # 0b1111
        assert mssb_index(100) == 6  # 0b1100100
    
    def test_mssb_index_zero_raises(self):
        """Test that MSSB raises error for 0."""
        with pytest.raises(ValueError):
            mssb_index(0)
    
    def test_mssb_index_negative_raises(self):
        """Test that MSSB raises error for negative numbers."""
        with pytest.raises(ValueError):
            mssb_index(-1)
    
    def test_lssb_index_single_bit(self):
        """Test LSSB for powers of 2."""
        assert lssb_index(1) == 0    # 0b1
        assert lssb_index(2) == 1    # 0b10
        assert lssb_index(4) == 2    # 0b100
        assert lssb_index(8) == 3    # 0b1000
        assert lssb_index(16) == 4   # 0b10000
    
    def test_lssb_index_multiple_bits(self):
        """Test LSSB for numbers with multiple bits set."""
        assert lssb_index(3) == 0    # 0b11 -> lowest is bit 0
        assert lssb_index(6) == 1    # 0b110 -> lowest is bit 1
        assert lssb_index(12) == 2   # 0b1100 -> lowest is bit 2
        assert lssb_index(10) == 1   # 0b1010 -> lowest is bit 1
    
    def test_lssb_index_zero_raises(self):
        """Test that LSSB raises error for 0."""
        with pytest.raises(ValueError):
            lssb_index(0)
    
    def test_set_clear_test_bit(self):
        """Test bit manipulation helpers."""
        x = 0
        x = set_bit(x, 0)
        assert x == 1
        assert check_bit(x, 0) == True
        assert check_bit(x, 1) == False
        
        x = set_bit(x, 2)
        assert x == 5  # 0b101
        assert check_bit(x, 2) == True
        
        x = clear_bit(x, 0)
        assert x == 4  # 0b100
        assert check_bit(x, 0) == False


class TestHFFSIndex:
    """Tests for HFFSIndex."""
    
    def test_priority_to_path_w3_d2(self):
        """Test path conversion with w=3, D=2."""
        index = HFFSIndex(w=3, D=2)  # P=9 priorities (0-8)
        
        # priority = path[0]*3 + path[1]
        assert index.priority_to_path(0) == [0, 0]
        assert index.priority_to_path(1) == [0, 1]
        assert index.priority_to_path(2) == [0, 2]
        assert index.priority_to_path(3) == [1, 0]
        assert index.priority_to_path(4) == [1, 1]
        assert index.priority_to_path(7) == [2, 1]  # 7 = 2*3 + 1
        assert index.priority_to_path(8) == [2, 2]
    
    def test_mark_nonempty_single(self):
        """Test marking a single priority as non-empty."""
        index = HFFSIndex(w=3, D=2)
        
        index.mark_nonempty(7)  # path [2, 1]
        
        # Root bitmap should have bit 2 set (third child)
        assert index.bitmaps[0][0] == 0b100  # bit 2 set
        
        # Level 1, node 2 should have bit 1 set
        assert index.bitmaps[1][2] == 0b010  # bit 1 set
        
        assert index.check_invariants()
    
    def test_mark_empty(self):
        """Test marking priorities empty."""
        index = HFFSIndex(w=3, D=2)
        
        index.mark_nonempty(7)
        index.mark_nonempty(2)  # path [0, 2]
        
        # Mark 7 empty
        index.mark_empty(7)
        
        # Root should now only have bit 0 set (for priority 2)
        assert index.bitmaps[0][0] == 0b001
        
        # Level 1, node 2 should be clear
        assert index.bitmaps[1][2] == 0
        
        assert index.check_invariants()
    
    def test_find_max_priority(self):
        """Test finding maximum priority."""
        index = HFFSIndex(w=3, D=2)
        
        index.mark_nonempty(2)
        index.mark_nonempty(7)
        
        assert index.find_max_priority() == 7
        
        index.mark_empty(7)
        assert index.find_max_priority() == 2
    
    def test_find_min_priority(self):
        """Test finding minimum priority."""
        index = HFFSIndex(w=3, D=2)
        
        index.mark_nonempty(2)
        index.mark_nonempty(7)
        
        assert index.find_min_priority() == 2
        
        index.mark_empty(2)
        assert index.find_min_priority() == 7


class TestBBQQueue:
    """Tests for BBQQueue."""
    
    def test_deterministic_w3_d2(self):
        """
        Deterministic test case:
        - w=3, D=2 (9 priorities)
        - enqueue at priorities 2 and 7
        - dequeue_max should return 7 first, then 2
        """
        q = BBQQueue(w=3, D=2)
        
        q.enqueue("item_p2", priority=2)
        q.enqueue("item_p7", priority=7)
        
        assert len(q) == 2
        
        item1, p1 = q.dequeue_max()
        assert p1 == 7
        assert item1 == "item_p7"
        
        item2, p2 = q.dequeue_max()
        assert p2 == 2
        assert item2 == "item_p2"
        
        assert q.is_empty()
    
    def test_fifo_same_priority(self):
        """Test FIFO ordering for items with same priority."""
        q = BBQQueue(w=3, D=2)
        
        q.enqueue("first", priority=5)
        q.enqueue("second", priority=5)
        q.enqueue("third", priority=5)
        
        item1, _ = q.dequeue_max()
        item2, _ = q.dequeue_max()
        item3, _ = q.dequeue_max()
        
        assert item1 == "first"
        assert item2 == "second"
        assert item3 == "third"
    
    def test_dequeue_min(self):
        """Test dequeue_min operation."""
        q = BBQQueue(w=3, D=2)
        
        q.enqueue("high", priority=8)
        q.enqueue("low", priority=1)
        q.enqueue("mid", priority=4)
        
        item, p = q.dequeue_min()
        assert p == 1
        assert item == "low"
    
    def test_peek_operations(self):
        """Test peek_max and peek_min."""
        q = BBQQueue(w=3, D=2)
        
        q.enqueue("a", priority=3)
        q.enqueue("b", priority=6)
        
        item_max, p_max = q.peek_max()
        assert p_max == 6
        assert item_max == "b"
        assert len(q) == 2  # Peek doesn't remove
        
        item_min, p_min = q.peek_min()
        assert p_min == 3
        assert item_min == "a"
        assert len(q) == 2
    
    def test_empty_queue_errors(self):
        """Test errors on empty queue operations."""
        q = BBQQueue(w=3, D=2)
        
        with pytest.raises(EmptyQueueError):
            q.dequeue_max()
        
        with pytest.raises(EmptyQueueError):
            q.dequeue_min()
        
        with pytest.raises(EmptyQueueError):
            q.peek_max()
        
        with pytest.raises(EmptyQueueError):
            q.peek_min()
    
    def test_invalid_priority(self):
        """Test error on invalid priority."""
        q = BBQQueue(w=3, D=2)  # P=9, valid: 0-8
        
        with pytest.raises(ValueError):
            q.enqueue("item", priority=9)
        
        with pytest.raises(ValueError):
            q.enqueue("item", priority=-1)
        
        with pytest.raises(ValueError):
            q.enqueue("item", priority=100)
    
    def test_mixed_operations(self):
        """Test interleaved enqueue and dequeue operations."""
        q = BBQQueue(w=4, D=2)  # P=16
        
        q.enqueue("a", 10)
        q.enqueue("b", 5)
        
        item, p = q.dequeue_max()
        assert p == 10
        
        q.enqueue("c", 15)
        q.enqueue("d", 3)
        
        item, p = q.dequeue_max()
        assert p == 15
        
        item, p = q.dequeue_min()
        assert p == 3
        
        item, p = q.dequeue_max()
        assert p == 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
