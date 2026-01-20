"""
Random equivalence tests: BBQQueue vs BaselinePQ.

These tests verify that BBQQueue produces the same results as the
baseline implementation for random operation sequences.
"""

import pytest
import random
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bbq.bbq_queue import BBQQueue, EmptyQueueError
from bbq.baseline import BaselinePQ


class TestRandomEquivalence:
    """Random equivalence tests comparing BBQQueue with BaselinePQ."""
    
    def run_equivalence_test(self, seed: int, num_ops: int, w: int, D: int,
                              enqueue_prob: float = 0.6):
        """
        Run a random sequence of operations on both queues and compare results.
        
        Args:
            seed: Random seed for reproducibility
            num_ops: Number of operations to perform
            w: Branching factor
            D: Depth
            enqueue_prob: Probability of enqueue vs dequeue
        """
        random.seed(seed)
        
        P = w ** D
        bbq = BBQQueue(w=w, D=D)
        baseline = BaselinePQ(max_priority=P)
        
        for op_idx in range(num_ops):
            if random.random() < enqueue_prob or bbq.is_empty():
                # Enqueue operation
                item = f"item_{op_idx}"
                priority = random.randint(0, P - 1)
                
                bbq.enqueue(item, priority)
                baseline.enqueue(item, priority)
                
                assert len(bbq) == len(baseline), f"Size mismatch after enqueue at op {op_idx}"
            else:
                # Dequeue operation (randomly max or min)
                if random.random() < 0.5:
                    # Dequeue max
                    bbq_result = bbq.dequeue_max()
                    baseline_result = baseline.dequeue_max()
                    
                    assert bbq_result == baseline_result, \
                        f"dequeue_max mismatch at op {op_idx}: BBQ={bbq_result}, Baseline={baseline_result}"
                else:
                    # Dequeue min
                    bbq_result = bbq.dequeue_min()
                    baseline_result = baseline.dequeue_min()
                    
                    assert bbq_result == baseline_result, \
                        f"dequeue_min mismatch at op {op_idx}: BBQ={bbq_result}, Baseline={baseline_result}"
                
                assert len(bbq) == len(baseline), f"Size mismatch after dequeue at op {op_idx}"
    
    def test_equivalence_10k_ops_seed_42(self):
        """10k operations with seed 42, w=64, D=2."""
        self.run_equivalence_test(seed=42, num_ops=10000, w=64, D=2)
    
    def test_equivalence_10k_ops_seed_123(self):
        """10k operations with seed 123, w=64, D=2."""
        self.run_equivalence_test(seed=123, num_ops=10000, w=64, D=2)
    
    def test_equivalence_small_w3_d2(self):
        """Smaller test with w=3, D=2 (9 priorities)."""
        self.run_equivalence_test(seed=42, num_ops=1000, w=3, D=2)
    
    def test_equivalence_w32_d3(self):
        """Test with w=32, D=3 (32768 priorities)."""
        self.run_equivalence_test(seed=42, num_ops=5000, w=32, D=3)
    
    def test_equivalence_high_enqueue_rate(self):
        """Test with 90% enqueue rate."""
        self.run_equivalence_test(seed=42, num_ops=5000, w=64, D=2, enqueue_prob=0.9)
    
    def test_equivalence_high_dequeue_rate(self):
        """Test with 30% enqueue rate (more dequeues)."""
        self.run_equivalence_test(seed=42, num_ops=5000, w=64, D=2, enqueue_prob=0.3)
    
    def test_drain_equivalence(self):
        """Test that draining both queues produces same sequence."""
        random.seed(99)
        
        w, D = 64, 2
        P = w ** D
        bbq = BBQQueue(w=w, D=D)
        baseline = BaselinePQ(max_priority=P)
        
        # Enqueue many items
        for i in range(1000):
            priority = random.randint(0, P - 1)
            bbq.enqueue(f"item_{i}", priority)
            baseline.enqueue(f"item_{i}", priority)
        
        # Drain using dequeue_max and compare
        while not bbq.is_empty():
            bbq_result = bbq.dequeue_max()
            baseline_result = baseline.dequeue_max()
            assert bbq_result == baseline_result
        
        assert baseline.is_empty()
    
    def test_min_drain_equivalence(self):
        """Test that draining with dequeue_min produces same sequence."""
        random.seed(77)
        
        w, D = 64, 2
        P = w ** D
        bbq = BBQQueue(w=w, D=D)
        baseline = BaselinePQ(max_priority=P)
        
        # Enqueue many items
        for i in range(1000):
            priority = random.randint(0, P - 1)
            bbq.enqueue(f"item_{i}", priority)
            baseline.enqueue(f"item_{i}", priority)
        
        # Drain using dequeue_min and compare
        while not bbq.is_empty():
            bbq_result = bbq.dequeue_min()
            baseline_result = baseline.dequeue_min()
            assert bbq_result == baseline_result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
