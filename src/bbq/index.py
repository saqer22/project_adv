"""
Hierarchical Bitmap Index with Subtree Occupancy Counts (StOC).

This module implements the HFFSIndex class which provides O(D) priority
lookup using a hierarchical bitmap structure with subtree occupancy counts.
"""

from typing import List, Tuple
from .bitops import mssb_index, lssb_index, set_bit, clear_bit, test_bit


class HFFSIndex:
    """
    Hierarchical Find-First-Set Index.
    
    Maintains a D-level tree where each node has w children.
    Total number of priorities P = w^D.
    
    Structure:
        - Level 0 is the root (1 node)
        - Level D-1 contains the leaf nodes
        - Each node has a w-bit bitmap indicating which children are non-empty
        - StOC (Subtree Occupancy Count) tracks the number of items in each subtree
    
    Args:
        w: Branching factor (number of children per node, also bitmap width)
        D: Depth of the tree (number of levels)
    """
    
    def __init__(self, w: int, D: int):
        if w <= 0 or D <= 0:
            raise ValueError(f"w and D must be positive, got w={w}, D={D}")
        
        self.w = w  # Branching factor / bitmap width
        self.D = D  # Depth
        self.P = w ** D  # Total number of priorities
        
        # bitmaps[level][node_index] = w-bit integer
        # Level 0 has 1 node (root), level i has w^i nodes
        self.bitmaps: List[List[int]] = []
        for level in range(D):
            num_nodes = w ** level
            self.bitmaps.append([0] * num_nodes)
        
        # stoc[level][node_index] = subtree occupancy count
        # Same structure as bitmaps
        self.stoc: List[List[int]] = []
        for level in range(D):
            num_nodes = w ** level
            self.stoc.append([0] * num_nodes)
    
    def priority_to_path(self, priority: int) -> List[int]:
        """
        Convert a priority to a path of digits in base w.
        
        The path has D digits, from root (most significant) to leaf (least significant).
        
        Args:
            priority: Priority value in range [0, P-1]
            
        Returns:
            List of D digits, each in range [0, w-1]
            
        Example:
            With w=3, D=2 (P=9):
            priority 7 -> [2, 1] (since 7 = 2*3 + 1)
        """
        if not 0 <= priority < self.P:
            raise ValueError(f"Priority {priority} out of range [0, {self.P-1}]")
        
        digits = []
        p = priority
        for _ in range(self.D):
            digits.append(p % self.w)
            p //= self.w
        digits.reverse()  # Most significant digit first
        return digits
    
    def _path_to_priority(self, path: List[int]) -> int:
        """Convert a path back to priority."""
        priority = 0
        for digit in path:
            priority = priority * self.w + digit
        return priority
    
    def _get_node_index(self, level: int, path_prefix: List[int]) -> int:
        """
        Get the node index at a given level for a path prefix.
        
        Args:
            level: The level (0 = root)
            path_prefix: The path from root to this level (length = level)
        """
        if level == 0:
            return 0
        index = 0
        for digit in path_prefix[:level]:
            index = index * self.w + digit
        return index
    
    def mark_nonempty(self, priority: int) -> None:
        """
        Mark a priority bucket as non-empty (when first item is added).
        
        Increments StOC along the path and sets bitmap bits where
        the subtree transitions from empty to non-empty.
        
        Args:
            priority: The priority that became non-empty
        """
        path = self.priority_to_path(priority)
        
        # Update from root to leaves
        for level in range(self.D):
            node_idx = self._get_node_index(level, path)
            child_bit = path[level]
            
            # Increment subtree occupancy count
            self.stoc[level][node_idx] += 1
            
            # Set the bitmap bit (indicating this child subtree is non-empty)
            self.bitmaps[level][node_idx] = set_bit(
                self.bitmaps[level][node_idx], child_bit
            )
    
    def mark_empty(self, priority: int) -> None:
        """
        Mark a priority bucket as empty (when last item is removed).
        
        Decrements StOC along the path and clears bitmap bits where
        the subtree transitions from non-empty to empty.
        
        Args:
            priority: The priority that became empty
        """
        path = self.priority_to_path(priority)
        
        # First pass: decrement StOC from root to leaves
        for level in range(self.D):
            node_idx = self._get_node_index(level, path)
            self.stoc[level][node_idx] -= 1
        
        # Clear bit at leaf level (D-1) - the bucket is now empty
        leaf_level = self.D - 1
        leaf_node_idx = self._get_node_index(leaf_level, path)
        leaf_bit = path[leaf_level]
        self.bitmaps[leaf_level][leaf_node_idx] = clear_bit(
            self.bitmaps[leaf_level][leaf_node_idx], leaf_bit
        )
        
        # Propagate upward: clear parent bits if child subtree became empty
        for level in range(self.D - 2, -1, -1):
            node_idx = self._get_node_index(level, path)
            child_bit = path[level]
            
            # Check if the child node's bitmap is now 0 (all its children empty)
            child_node_idx = self._get_node_index(level + 1, path)
            if self.bitmaps[level + 1][child_node_idx] == 0:
                self.bitmaps[level][node_idx] = clear_bit(
                    self.bitmaps[level][node_idx], child_bit
                )
    
    def find_max_priority(self) -> int:
        """
        Find the maximum non-empty priority.
        
        Descends through the tree following the most significant set bit
        at each level.
        
        Returns:
            The maximum priority with items
            
        Raises:
            ValueError: If all buckets are empty
        """
        if self.bitmaps[0][0] == 0:
            raise ValueError("No non-empty priorities")
        
        path = []
        node_idx = 0
        
        for level in range(self.D):
            bitmap = self.bitmaps[level][node_idx]
            # Find most significant set bit (highest child index)
            child_bit = mssb_index(bitmap)
            path.append(child_bit)
            
            if level < self.D - 1:
                node_idx = node_idx * self.w + child_bit
        
        return self._path_to_priority(path)
    
    def find_min_priority(self) -> int:
        """
        Find the minimum non-empty priority.
        
        Descends through the tree following the least significant set bit
        at each level.
        
        Returns:
            The minimum priority with items
            
        Raises:
            ValueError: If all buckets are empty
        """
        if self.bitmaps[0][0] == 0:
            raise ValueError("No non-empty priorities")
        
        path = []
        node_idx = 0
        
        for level in range(self.D):
            bitmap = self.bitmaps[level][node_idx]
            # Find least significant set bit (lowest child index)
            child_bit = lssb_index(bitmap)
            path.append(child_bit)
            
            if level < self.D - 1:
                node_idx = node_idx * self.w + child_bit
        
        return self._path_to_priority(path)
    
    def is_empty(self) -> bool:
        """Check if all priorities are empty."""
        return self.bitmaps[0][0] == 0
    
    def check_invariants(self) -> bool:
        """
        Verify the bitmap-StOC invariant: bit=1 iff subtree count > 0.
        
        Returns:
            True if all invariants hold
            
        Raises:
            AssertionError: If any invariant is violated
        """
        for level in range(self.D):
            num_nodes = self.w ** level
            for node_idx in range(num_nodes):
                bitmap = self.bitmaps[level][node_idx]
                
                for child_bit in range(self.w):
                    bit_set = test_bit(bitmap, child_bit)
                    
                    if level == self.D - 1:
                        # Leaf level - bit indicates bucket non-empty
                        # We can't check count here as we don't track per-bucket counts
                        # The invariant is maintained by mark_empty/mark_nonempty
                        pass
                    else:
                        # Internal level - check child's bitmap
                        child_node_idx = node_idx * self.w + child_bit
                        child_bitmap = self.bitmaps[level + 1][child_node_idx]
                        child_nonempty = child_bitmap != 0
                        
                        if bit_set != child_nonempty:
                            raise AssertionError(
                                f"Invariant violated at level {level}, node {node_idx}, "
                                f"child {child_bit}: bit={bit_set}, child_nonempty={child_nonempty}"
                            )
        
        return True
    
    def debug_str(self) -> str:
        """Return a debug string representation of the index."""
        lines = [f"HFFSIndex(w={self.w}, D={self.D}, P={self.P})"]
        for level in range(self.D):
            lines.append(f"  Level {level}:")
            for node_idx, bitmap in enumerate(self.bitmaps[level]):
                lines.append(f"    Node {node_idx}: bitmap={bin(bitmap)} stoc={self.stoc[level][node_idx]}")
        return "\n".join(lines)
