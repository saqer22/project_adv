#!/usr/bin/env python3
"""
Benchmark script for BBQ Priority Queue.

Compares BBQQueue performance against BaselinePQ for various workloads.
"""

import sys
import os
import time
import random
import csv
from typing import List, Tuple, Dict
from dataclasses import dataclass

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bbq.bbq_queue import BBQQueue, EmptyQueueError
from bbq.baseline import BaselinePQ


@dataclass
class BenchmarkResult:
    """Stores results from a single benchmark run."""
    name: str
    queue_type: str
    config: str
    num_ops: int
    total_time_sec: float
    ops_per_sec: float
    avg_ns_per_op: float


def benchmark_mixed_workload(queue, num_ops: int, enqueue_prob: float = 0.5,
                              seed: int = 42) -> float:
    """
    Benchmark mixed enqueue/dequeue workload.
    
    Args:
        queue: Queue instance (BBQQueue or BaselinePQ)
        num_ops: Number of operations
        enqueue_prob: Probability of enqueue vs dequeue_max
        seed: Random seed
        
    Returns:
        Total time in seconds
    """
    random.seed(seed)
    
    if hasattr(queue, 'P'):
        max_p = queue.P
    else:
        max_p = queue.max_priority
    
    start_time = time.perf_counter()
    
    for i in range(num_ops):
        if random.random() < enqueue_prob or queue.is_empty():
            priority = random.randint(0, max_p - 1)
            queue.enqueue(i, priority)
        else:
            try:
                queue.dequeue_max()
            except (EmptyQueueError, ValueError):
                # Queue might be empty due to timing
                priority = random.randint(0, max_p - 1)
                queue.enqueue(i, priority)
    
    end_time = time.perf_counter()
    return end_time - start_time


def benchmark_burst_then_drain(queue, num_items: int, seed: int = 42) -> float:
    """
    Benchmark burst enqueue followed by complete drain.
    
    Args:
        queue: Queue instance
        num_items: Number of items to enqueue then drain
        seed: Random seed
        
    Returns:
        Total time in seconds
    """
    random.seed(seed)
    
    if hasattr(queue, 'P'):
        max_p = queue.P
    else:
        max_p = queue.max_priority
    
    # Pre-generate priorities
    priorities = [random.randint(0, max_p - 1) for _ in range(num_items)]
    
    start_time = time.perf_counter()
    
    # Burst enqueue
    for i, p in enumerate(priorities):
        queue.enqueue(i, p)
    
    # Drain
    while not queue.is_empty():
        queue.dequeue_max()
    
    end_time = time.perf_counter()
    return end_time - start_time


def run_benchmarks(num_ops_list: List[int] = None,
                   configs: List[Tuple[int, int]] = None,
                   num_runs: int = 3) -> List[BenchmarkResult]:
    """
    Run all benchmarks and collect results.
    
    Args:
        num_ops_list: List of operation counts to test
        configs: List of (w, D) configurations
        num_runs: Number of runs per benchmark (results averaged)
        
    Returns:
        List of BenchmarkResult objects
    """
    if num_ops_list is None:
        num_ops_list = [10000, 50000, 100000]
    
    if configs is None:
        configs = [(64, 2), (32, 3)]  # Default configs
    
    results = []
    
    print("Running benchmarks...")
    print("=" * 70)
    
    for w, D in configs:
        P = w ** D
        config_str = f"w={w}, D={D}, P={P}"
        print(f"\nConfiguration: {config_str}")
        print("-" * 50)
        
        for num_ops in num_ops_list:
            print(f"\n  Operations: {num_ops:,}")
            
            # Workload A: 50/50 mixed
            for queue_name, queue_factory in [
                ("BBQQueue", lambda: BBQQueue(w=w, D=D)),
                ("BaselinePQ", lambda: BaselinePQ(max_priority=P))
            ]:
                times = []
                for run in range(num_runs):
                    queue = queue_factory()
                    t = benchmark_mixed_workload(queue, num_ops, enqueue_prob=0.5, seed=42+run)
                    times.append(t)
                
                avg_time = sum(times) / len(times)
                ops_per_sec = num_ops / avg_time
                ns_per_op = (avg_time * 1e9) / num_ops
                
                result = BenchmarkResult(
                    name="Mixed 50/50",
                    queue_type=queue_name,
                    config=config_str,
                    num_ops=num_ops,
                    total_time_sec=avg_time,
                    ops_per_sec=ops_per_sec,
                    avg_ns_per_op=ns_per_op
                )
                results.append(result)
                
                print(f"    {queue_name:12} Mixed 50/50: {ops_per_sec:>12,.0f} ops/sec, {ns_per_op:>8.1f} ns/op")
            
            # Workload B: Burst then drain
            for queue_name, queue_factory in [
                ("BBQQueue", lambda: BBQQueue(w=w, D=D)),
                ("BaselinePQ", lambda: BaselinePQ(max_priority=P))
            ]:
                times = []
                for run in range(num_runs):
                    queue = queue_factory()
                    t = benchmark_burst_then_drain(queue, num_ops // 2, seed=42+run)
                    times.append(t)
                
                avg_time = sum(times) / len(times)
                total_ops = num_ops  # enqueue + dequeue = num_ops
                ops_per_sec = total_ops / avg_time
                ns_per_op = (avg_time * 1e9) / total_ops
                
                result = BenchmarkResult(
                    name="Burst+Drain",
                    queue_type=queue_name,
                    config=config_str,
                    num_ops=total_ops,
                    total_time_sec=avg_time,
                    ops_per_sec=ops_per_sec,
                    avg_ns_per_op=ns_per_op
                )
                results.append(result)
                
                print(f"    {queue_name:12} Burst+Drain: {ops_per_sec:>12,.0f} ops/sec, {ns_per_op:>8.1f} ns/op")
    
    return results


def print_results_table(results: List[BenchmarkResult]):
    """Print results as a formatted table."""
    print("\n" + "=" * 90)
    print("BENCHMARK RESULTS SUMMARY")
    print("=" * 90)
    
    # Group by config
    by_config: Dict[str, List[BenchmarkResult]] = {}
    for r in results:
        if r.config not in by_config:
            by_config[r.config] = []
        by_config[r.config].append(r)
    
    for config, config_results in by_config.items():
        print(f"\n{config}")
        print("-" * 80)
        print(f"{'Workload':<15} {'Queue':<12} {'Ops':>10} {'Time (s)':>10} {'Ops/sec':>15} {'ns/op':>10}")
        print("-" * 80)
        
        for r in config_results:
            print(f"{r.name:<15} {r.queue_type:<12} {r.num_ops:>10,} {r.total_time_sec:>10.3f} "
                  f"{r.ops_per_sec:>15,.0f} {r.avg_ns_per_op:>10.1f}")


def save_results_csv(results: List[BenchmarkResult], filepath: str):
    """Save results to CSV file."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Workload', 'QueueType', 'Config', 'NumOps', 
                        'TotalTimeSec', 'OpsPerSec', 'AvgNsPerOp'])
        
        for r in results:
            writer.writerow([r.name, r.queue_type, r.config, r.num_ops,
                           f"{r.total_time_sec:.6f}", f"{r.ops_per_sec:.0f}", 
                           f"{r.avg_ns_per_op:.1f}"])
    
    print(f"\nResults saved to: {filepath}")


def benchmark_memory_usage(configs: List[Tuple[int, int]], num_items: int = 1000):
    """
    Benchmark memory usage for lazy vs eager bucket allocation.
    """
    print("\n" + "=" * 70)
    print("MEMORY USAGE ANALYSIS")
    print("=" * 70)
    
    for w, D in configs:
        P = w ** D
        print(f"\nConfiguration: w={w}, D={D}, P={P:,}")
        print("-" * 50)
        
        # Test with sparse priorities (use only 10% of priority range)
        sparse_priorities = [random.randint(0, P - 1) for _ in range(num_items)]
        unique_priorities = len(set(sparse_priorities))
        
        # Lazy mode
        q_lazy = BBQQueue(w=w, D=D, lazy_buckets=True)
        for i, p in enumerate(sparse_priorities):
            q_lazy.enqueue(f"item_{i}", p)
        
        lazy_stats = q_lazy.memory_usage()
        
        # Eager mode
        q_eager = BBQQueue(w=w, D=D, lazy_buckets=False)
        for i, p in enumerate(sparse_priorities):
            q_eager.enqueue(f"item_{i}", p)
        
        eager_stats = q_eager.memory_usage()
        
        print(f"  Items: {num_items}, Unique priorities used: {unique_priorities}")
        print(f"  Lazy mode:  {lazy_stats['active_buckets']:,} buckets ({lazy_stats['memory_savings_pct']:.1f}% savings)")
        print(f"  Eager mode: {P:,} buckets pre-allocated")


def main():
    print("BBQ Priority Queue Benchmark")
    print("=" * 70)
    print()
    
    # Extended configurations including larger P
    configs = [
        (64, 2),   # P = 4,096
        (32, 3),   # P = 32,768
        (16, 2),   # P = 256
    ]
    
    # Run benchmarks
    results = run_benchmarks(
        num_ops_list=[10000, 50000, 100000],
        configs=configs,
        num_runs=3
    )
    
    # Print summary table
    print_results_table(results)
    
    # Save to CSV
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'report', 'figures', 'results.csv')
    save_results_csv(results, csv_path)
    
    # Memory usage analysis
    benchmark_memory_usage(configs, num_items=5000)
    
    # Performance comparison
    print("\n" + "=" * 70)
    print("PERFORMANCE ANALYSIS")
    print("=" * 70)
    
    # Calculate speedup/slowdown for each config
    for w, D in configs:
        config_str = f"w={w}, D={D}, P={w**D}"
        print(f"\n{config_str}:")
        
        config_results = [r for r in results if r.config == config_str]
        
        for workload in ["Mixed 50/50", "Burst+Drain"]:
            workload_results = [r for r in config_results if r.name == workload]
            
            bbq_results = [r for r in workload_results if r.queue_type == "BBQQueue"]
            baseline_results = [r for r in workload_results if r.queue_type == "BaselinePQ"]
            
            if bbq_results and baseline_results:
                # Average across all num_ops for this workload
                avg_bbq_ns = sum(r.avg_ns_per_op for r in bbq_results) / len(bbq_results)
                avg_baseline_ns = sum(r.avg_ns_per_op for r in baseline_results) / len(baseline_results)
                
                speedup = avg_baseline_ns / avg_bbq_ns
                if speedup >= 1:
                    print(f"  {workload}: BBQ is {speedup:.2f}x faster than Baseline")
                else:
                    print(f"  {workload}: BBQ is {1/speedup:.2f}x slower than Baseline")
    
    print("\n" + "=" * 70)
    print("BENCHMARK COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()