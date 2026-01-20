# BBQ Priority Queue - Implementation Report

## 1. Overview

This report documents the implementation of BBQ (Bitmap-Based Queue), a hierarchical bitmap-based priority queue data structure. The implementation is based on the concept of using hierarchical bitmaps with subtree occupancy counts (StOC) for efficient priority lookup.

### Key Features

- **O(D) priority operations**: Finding max/min priority takes O(D) time
- **FIFO ordering**: Items with the same priority maintain insertion order
- **Configurable**: Priority range P = w^D is configurable

### Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| w | Branching factor / bitmap width | 64 |
| D | Tree depth (levels) | 2 |
| P | Total priorities (w^D) | 4,096 |

## 2. Data Structure Design

### 2.1 Component Mapping

```
BBQQueue
├── buckets[P]          # Array of deques, one per priority
├── index: HFFSIndex    # Hierarchical bitmap index
│   ├── bitmaps[D]      # Bitmap at each level
│   └── stoc[D]         # Subtree occupancy counts
└── _size               # Total item count
```

### 2.2 Hierarchical Bitmap Structure

For w=3, D=2 (P=9 priorities):

```
Level 0 (Root):     [ bitmap_0 ]
                    /    |    \
Level 1 (Leaves): [b_0] [b_1] [b_2]
                   |||   |||   |||
Priorities:       012   345   678
```

Each bitmap is a w-bit integer where bit i is set iff child i (or its subtree) contains items.

### 2.3 Priority to Path Mapping

Priority p is converted to a path of D digits in base w:

```
priority = path[0] * w^(D-1) + path[1] * w^(D-2) + ... + path[D-1]

Example (w=3, D=2):
  Priority 7 = 2*3 + 1 = [2, 1]
  Priority 2 = 0*3 + 2 = [0, 2]
```

## 3. Worked Example

Configuration: w=3, D=2 (P=9)

### Step 1: Initial State

```
Buckets: [empty] × 9
Root bitmap: 000 (binary)
```

### Step 2: Enqueue Operations

**enqueue("task_A", priority=2)**
- Path: [0, 2]
- Set bit 0 at level 0 (root)
- Set bit 2 at level 1, node 0

```
Root bitmap: 001
Level 1:
  Node 0: 100
  Node 1: 000
  Node 2: 000
Buckets[2]: [task_A]
```

**enqueue("task_B", priority=7)**
- Path: [2, 1]
- Set bit 2 at level 0
- Set bit 1 at level 1, node 2

```
Root bitmap: 101
Level 1:
  Node 0: 100
  Node 1: 000
  Node 2: 010
Buckets[2]: [task_A]
Buckets[7]: [task_B]
```

**enqueue("task_C", priority=7)**
- Path: [2, 1]
- Bits already set (bucket non-empty)
- Just add to bucket

```
Buckets[7]: [task_C, task_B]  # task_B will be dequeued first (FIFO)
```

### Step 3: Dequeue Max

**dequeue_max() → (task_B, 7)**

1. Root bitmap = 101 (binary)
2. MSSB = bit 2 → follow child 2
3. Node 2 bitmap = 010 (binary)
4. MSSB = bit 1 → priority = 2*3 + 1 = 7
5. Pop from bucket[7] → task_B
6. Bucket[7] still has task_C, bitmap unchanged

**dequeue_max() → (task_C, 7)**

1. Same path to priority 7
2. Pop from bucket[7] → task_C
3. Bucket[7] now empty → clear bits

```
Root bitmap: 001  (bit 2 cleared)
Node 2 bitmap: 000
```

## 4. Correctness Testing

### 4.1 Test Summary

| Test Category | Tests | Description |
|--------------|-------|-------------|
| Deterministic | 15 | Fixed input/output verification |
| Random Equivalence | 8 | Compare with baseline (10k+ ops) |
| Invariant Checks | 6 | Verify internal consistency |

### 4.2 Key Test Cases

1. **FIFO ordering**: Multiple items at same priority dequeue in insertion order
2. **Priority ordering**: dequeue_max returns highest priority first
3. **Edge cases**: Empty queue, invalid priority, single item
4. **Invariants**: bitmap bit=1 iff subtree has items

### 4.3 Random Equivalence Results

```
Seed 42, 10k ops: PASS (BBQ == Baseline)
Seed 123, 10k ops: PASS (BBQ == Baseline)
Various configs: PASS
```

## 5. Benchmark Results

### 5.1 Test Environment

- Python 3.x (pure Python implementation)
- Operations: enqueue, dequeue_max, dequeue_min

### 5.2 Results Table

<!-- Paste results from benchmark.py output -->

| Config | Workload | BBQ (ops/sec) | Baseline (ops/sec) | Speedup |
|--------|----------|---------------|-------------------|---------|
| w=64, D=2 | Mixed 50/50 | [TBD] | [TBD] | [TBD] |
| w=64, D=2 | Burst+Drain | [TBD] | [TBD] | [TBD] |
| w=32, D=3 | Mixed 50/50 | [TBD] | [TBD] | [TBD] |
| w=32, D=3 | Burst+Drain | [TBD] | [TBD] | [TBD] |

### 5.3 Analysis

[To be filled after running benchmarks]

**Expected Characteristics:**
- BBQ has predictable O(D) per operation
- Baseline uses heap with O(log n) operations
- BBQ may have higher constant factors in pure Python
- Benefit increases with more priority levels

## 6. Limitations

### 6.1 Implementation Limitations

1. **Pure Python**: No hardware acceleration or SIMD
2. **No pipelining**: Sequential operation processing
3. **No coloring**: No conflict resolution for parallel access
4. **Integer priorities**: Only supports priorities in [0, P-1]

### 6.2 Compared to Hardware BBQ

The original BBQ paper describes hardware optimizations not present here:
- Parallel bitmap scanning
- Pipelined operations
- Memory banking with coloring
- FPGA/ASIC implementation

## 7. Conclusion

This implementation demonstrates the BBQ algorithm's core concepts:
- Hierarchical bitmap indexing
- Subtree occupancy counting
- O(D) priority lookup
- FIFO ordering within priorities

The implementation correctly matches the baseline priority queue for all tested scenarios, validating the algorithmic correctness.

## Appendix A: File Listing

```
src/bbq/
├── __init__.py     - Package exports
├── bitops.py       - MSSB/LSSB bit operations
├── index.py        - HFFSIndex implementation
├── bbq_queue.py    - BBQQueue implementation
└── baseline.py     - Reference priority queue

tests/
├── test_small_cases.py        - Unit tests
├── test_random_equivalence.py - Random tests
└── test_invariants.py         - Invariant tests

scripts/
├── demo_example.py  - Worked example
└── benchmark.py     - Performance benchmarks
```

## Appendix B: Demo Output

[Paste output from `python scripts/demo_example.py`]
