# BBQ - Bitmap-based Priority Queue

A Python implementation of hierarchical bitmap-based priority queues with O(D) priority lookup and FIFO ordering within each priority level.

## Overview

BBQ (Bitmap-Based Queue) implements a priority queue using hierarchical bitmaps and subtree occupancy counts (StOC). This data structure provides:

- **O(D) priority lookup**: Finding max/min priority takes O(D) time where D is the tree depth
- **O(1) enqueue/dequeue per bucket**: Once the priority is known, operations are constant time
- **FIFO ordering**: Items with the same priority are dequeued in FIFO order
- **Configurable priority range**: P = w^D total priority levels

## Project Structure

```
bbq-python/
├── src/bbq/
│   ├── __init__.py      # Package exports
│   ├── bitops.py        # Bit manipulation utilities (MSSB, LSSB)
│   ├── index.py         # HFFSIndex - hierarchical bitmap index with StOC
│   ├── bbq_queue.py     # BBQQueue - main priority queue implementation
│   └── baseline.py      # BaselinePQ - reference implementation for testing
├── tests/
│   ├── conftest.py      # pytest configuration
│   ├── test_small_cases.py        # Deterministic unit tests
│   ├── test_random_equivalence.py # Random equivalence tests vs baseline
│   └── test_invariants.py         # Invariant checking tests
├── scripts/
│   ├── demo_example.py  # Worked example for documentation
│   └── benchmark.py     # Performance benchmarks
├── report/
│   └── figures/         # Benchmark results (CSV)
└── README.md
```

## Installation

No external dependencies required for the core library. For testing:

```bash
pip install pytest
```

## Quick Start

```python
from bbq import BBQQueue, EmptyQueueError

# Create a queue with 4096 priority levels (w=64, D=2)
q = BBQQueue(w=64, D=2)

# Enqueue items with priorities (higher = more urgent)
q.enqueue("urgent_task", priority=1000)
q.enqueue("normal_task", priority=500)
q.enqueue("low_task", priority=100)

# Dequeue highest priority item
item, priority = q.dequeue_max()  # ("urgent_task", 1000)

# Peek without removing
item, priority = q.peek_max()  # ("normal_task", 500)

# Dequeue lowest priority
item, priority = q.dequeue_min()  # ("low_task", 100)

# Check queue state
print(len(q))       # Number of items
print(q.is_empty()) # True/False
```

## API Reference

### BBQQueue

```python
class BBQQueue:
    def __init__(self, w: int = 64, D: int = 2)
    def enqueue(self, item: Any, priority: int) -> None
    def dequeue_max(self) -> Tuple[Any, int]
    def dequeue_min(self) -> Tuple[Any, int]
    def peek_max(self) -> Tuple[Any, int]
    def peek_min(self) -> Tuple[Any, int]
    def __len__(self) -> int
    def is_empty(self) -> bool
```

### Configuration

| Config | Priorities (P) | Use Case |
|--------|---------------|----------|
| w=64, D=2 | 4,096 | General purpose |
| w=32, D=3 | 32,768 | More priority levels |
| w=3, D=2 | 9 | Testing/demos |

### Exceptions

- `EmptyQueueError`: Raised when dequeuing/peeking from an empty queue
- `ValueError`: Raised for invalid priority values

## Running the Demo

The demo script shows a worked example with w=3, D=2 configuration:

```bash
cd bbq-python
python scripts/demo_example.py
```

Output includes:
- Priority to path mapping
- Step-by-step bitmap operations
- Bucket contents after each operation
- MSSB path traversal explanation

## Running Tests

```bash
cd bbq-python

# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_small_cases.py -v

# Run with coverage
python -m pytest tests/ --cov=src/bbq
```

### Test Categories

1. **test_small_cases.py**: Deterministic unit tests
   - Bitops functions (MSSB, LSSB)
   - HFFSIndex operations
   - BBQQueue basic operations
   - Edge cases and error handling

2. **test_random_equivalence.py**: Random testing
   - 10k operations with fixed seeds
   - Compares BBQQueue vs BaselinePQ outputs
   - Various configurations (w=64/D=2, w=32/D=3)

3. **test_invariants.py**: Invariant verification
   - Bitmap-StOC consistency
   - Size tracking accuracy
   - Operations maintain valid state

## Running Benchmarks

```bash
cd bbq-python
python scripts/benchmark.py
```

### Benchmark Workloads

**A) Mixed 50/50**: Alternating enqueue/dequeue_max operations
**B) Burst+Drain**: Bulk enqueue followed by complete drain

### Sample Output

```
Configuration: w=64, D=2, P=4096
--------------------------------------------------
    BBQQueue     Mixed 50/50:     1,234,567 ops/sec,   810.0 ns/op
    BaselinePQ   Mixed 50/50:       987,654 ops/sec,  1012.5 ns/op
```

Results are saved to `report/figures/results.csv`

## Algorithm Details

### Hierarchical Bitmap Index

The index maintains a D-level tree where each node has w children:
- **Level 0**: Root node (1 node)
- **Level D-1**: Leaf nodes (w^(D-1) nodes)
- Each node has a w-bit bitmap indicating which children have items

### Operations

**find_max_priority()**:
1. Start at root
2. Find Most Significant Set Bit (MSSB) in bitmap
3. Descend to that child
4. Repeat until leaf level
5. Compute priority from path

**mark_nonempty(priority)**:
1. Convert priority to path (base-w digits)
2. For each level: set bit for this child
3. Increment subtree occupancy counts

### Complexity

| Operation | Time Complexity |
|-----------|-----------------|
| enqueue | O(D) |
| dequeue_max | O(D) |
| dequeue_min | O(D) |
| peek_max | O(D) |
| peek_min | O(D) |

Space: O(P) for buckets + O(P/w) for bitmaps

## Limitations

- Pure Python implementation (no hardware acceleration)
- No pipeline optimization (as in hardware BBQ)
- No coloring scheme for conflict resolution
- Integer priorities only (0 to P-1)

## License

MIT License
