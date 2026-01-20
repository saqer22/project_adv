#!/usr/bin/env python3
"""
Demo Example for BBQ Priority Queue.

This script demonstrates the BBQ data structure with w=3, D=2 configuration,
showing the hierarchical bitmap operations for a worked example suitable
for inclusion in a report.

Configuration: w=3, D=2
- Total priorities P = 3^2 = 9 (priorities 0-8)
- 2-level tree with branching factor 3
- Priority to path mapping:
    0 -> [0,0], 1 -> [0,1], 2 -> [0,2]
    3 -> [1,0], 4 -> [1,1], 5 -> [1,2]
    6 -> [2,0], 7 -> [2,1], 8 -> [2,2]
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bbq.bbq_queue import BBQQueue
from bbq.index import HFFSIndex
from bbq.bitops import mssb_index


def format_bitmap(val: int, width: int = 3) -> str:
    """Format a bitmap value as binary with leading zeros."""
    return f"{val:0{width}b}"


def print_separator():
    print("=" * 60)


def print_tree_state(q: BBQQueue, title: str):
    """Print the current state of the hierarchical bitmap tree."""
    print(f"\n{title}")
    print("-" * 40)
    
    index = q.index
    
    # Level 0 (root)
    root_bitmap = index.bitmaps[0][0]
    print(f"Level 0 (Root):")
    print(f"  Node 0: bitmap = {format_bitmap(root_bitmap)} (decimal: {root_bitmap})")
    print(f"          Children with items: ", end="")
    children = [i for i in range(index.w) if root_bitmap & (1 << i)]
    print(children if children else "none")
    
    # Level 1 (leaves)
    print(f"\nLevel 1 (Leaves):")
    for node_idx in range(index.w):
        bitmap = index.bitmaps[1][node_idx]
        if bitmap > 0:
            print(f"  Node {node_idx}: bitmap = {format_bitmap(bitmap)} (decimal: {bitmap})")
            priorities = [node_idx * index.w + i for i in range(index.w) if bitmap & (1 << i)]
            print(f"          Active priorities: {priorities}")


def print_bucket_state(q: BBQQueue):
    """Print the current state of all non-empty buckets."""
    print("\nBucket Contents:")
    print("-" * 40)
    has_items = False
    for p in range(q.P):
        if len(q.buckets[p]) > 0:
            has_items = True
            items = list(q.buckets[p])
            # Show order: oldest (will be dequeued first) -> newest
            print(f"  Priority {p}: {items[::-1]} (left=oldest, right=newest)")
    if not has_items:
        print("  (all buckets empty)")


def explain_dequeue_max(q: BBQQueue) -> tuple:
    """Explain the dequeue_max process step by step."""
    if q.is_empty():
        print("  Queue is empty!")
        return None, None
    
    index = q.index
    
    print("\n  Finding maximum priority:")
    print("  " + "-" * 35)
    
    # Level 0
    root_bitmap = index.bitmaps[0][0]
    print(f"  Level 0: Root bitmap = {format_bitmap(root_bitmap)}")
    mssb = mssb_index(root_bitmap)
    print(f"           Most Significant Set Bit (MSSB) index = {mssb}")
    print(f"           -> Follow child {mssb}")
    
    # Level 1
    node_idx = mssb
    level1_bitmap = index.bitmaps[1][node_idx]
    print(f"  Level 1: Node {node_idx} bitmap = {format_bitmap(level1_bitmap)}")
    mssb_1 = mssb_index(level1_bitmap)
    print(f"           MSSB index = {mssb_1}")
    
    # Final priority
    final_priority = node_idx * index.w + mssb_1
    print(f"           -> Final priority = {node_idx} * {index.w} + {mssb_1} = {final_priority}")
    
    # Now actually dequeue
    item, priority = q.dequeue_max()
    print(f"\n  Dequeued: item='{item}', priority={priority}")
    
    return item, priority


def main():
    print("=" * 60)
    print("BBQ Priority Queue - Worked Example")
    print("Configuration: w=3, D=2 (P=9 priorities: 0-8)")
    print("=" * 60)
    
    # Create queue
    q = BBQQueue(w=3, D=2)
    
    print("\nPriority to Path Mapping:")
    print("-" * 40)
    for p in range(q.P):
        path = q.index.priority_to_path(p)
        print(f"  Priority {p} -> path {path}")
    
    print_separator()
    print("\nSTEP 1: Enqueue items at priorities [2, 7, 7, 1]")
    print_separator()
    
    # Enqueue items
    operations = [
        ("task_A", 2),
        ("task_B", 7),
        ("task_C", 7),  # Same priority as B - tests FIFO
        ("task_D", 1),
    ]
    
    for item, priority in operations:
        print(f"\n>>> enqueue('{item}', priority={priority})")
        path = q.index.priority_to_path(priority)
        print(f"    Path for priority {priority}: {path}")
        q.enqueue(item, priority)
        print_tree_state(q, f"Tree state after enqueueing '{item}':")
    
    print_bucket_state(q)
    
    print_separator()
    print("\nSTEP 2: Dequeue all items using dequeue_max()")
    print_separator()
    
    dequeue_count = 1
    while not q.is_empty():
        print(f"\n>>> dequeue_max() - Operation #{dequeue_count}")
        item, priority = explain_dequeue_max(q)
        print_tree_state(q, "Tree state after dequeue:")
        print_bucket_state(q)
        dequeue_count += 1
    
    print_separator()
    print("\nFINAL SUMMARY")
    print_separator()
    print("""
Dequeue order (max-first):
  1. task_B at priority 7 (first in at priority 7)
  2. task_C at priority 7 (second in at priority 7, FIFO)
  3. task_A at priority 2
  4. task_D at priority 1

Key observations:
  - Higher priority (7) dequeued before lower (2, 1)
  - FIFO ordering within same priority (task_B before task_C)
  - O(D)=O(2) bitmap operations per dequeue
  - Bitmap bit set/clear only when bucket transitions empty<->non-empty
""")
    
    print_separator()
    print("\nDEMO: dequeue_min() behavior")
    print_separator()
    
    q2 = BBQQueue(w=3, D=2)
    q2.enqueue("low_priority", 1)
    q2.enqueue("high_priority", 8)
    q2.enqueue("mid_priority", 4)
    
    print("\nEnqueued items at priorities 1, 8, 4")
    print_bucket_state(q2)
    
    print("\n>>> dequeue_min():")
    item, p = q2.dequeue_min()
    print(f"    Returned: ('{item}', {p})")
    
    print("\n>>> dequeue_min():")
    item, p = q2.dequeue_min()
    print(f"    Returned: ('{item}', {p})")
    
    print("\n>>> dequeue_min():")
    item, p = q2.dequeue_min()
    print(f"    Returned: ('{item}', {p})")


if __name__ == "__main__":
    main()
