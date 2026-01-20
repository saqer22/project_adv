"""
Bit operations for BBQ priority queue.

Provides efficient bit manipulation functions for finding
most/least significant set bits in integers.

Optimizations:
- Pre-computed lookup tables (LUT) for 8-bit chunks
- Inline bit manipulation for common cases
- Reduced function call overhead
"""

from typing import Tuple
from array import array

# ============================================================================
# LOOKUP TABLES FOR FAST BIT OPERATIONS
# ============================================================================

# LUT for Most Significant Set Bit index in 8-bit values (0-255)
# _MSSB_LUT[x] = index of highest set bit in x (0-7), or -1 if x=0
_MSSB_LUT: Tuple[int, ...] = tuple(
    -1 if x == 0 else x.bit_length() - 1 for x in range(256)
)

# LUT for Least Significant Set Bit index in 8-bit values (0-255)
# _LSSB_LUT[x] = index of lowest set bit in x (0-7), or -1 if x=0
_LSSB_LUT: Tuple[int, ...] = tuple(
    -1 if x == 0 else (x & -x).bit_length() - 1 for x in range(256)
)

# LUT for population count (number of set bits) in 8-bit values
_POPCOUNT_LUT: Tuple[int, ...] = tuple(bin(x).count('1') for x in range(256))


def mssb_index(x: int) -> int:
    """
    Return the index (0-based from LSB) of the most significant set bit.
    
    Args:
        x: A positive integer (must be > 0)
        
    Returns:
        The 0-based index of the most significant set bit.
        
    Raises:
        ValueError: If x is 0 or negative.
        
    Examples:
        >>> mssb_index(1)   # binary: 1
        0
        >>> mssb_index(8)   # binary: 1000
        3
        >>> mssb_index(7)   # binary: 111
        2
    """
    if x <= 0:
        raise ValueError(f"mssb_index requires x > 0, got {x}")
    return x.bit_length() - 1


def lssb_index(x: int) -> int:
    """
    Return the index (0-based from LSB) of the least significant set bit.
    
    Uses the property that x & -x isolates the lowest set bit.
    
    Args:
        x: A positive integer (must be > 0)
        
    Returns:
        The 0-based index of the least significant set bit.
        
    Raises:
        ValueError: If x is 0 or negative.
        
    Examples:
        >>> lssb_index(1)   # binary: 1
        0
        >>> lssb_index(8)   # binary: 1000
        3
        >>> lssb_index(6)   # binary: 110
        1
    """
    if x <= 0:
        raise ValueError(f"lssb_index requires x > 0, got {x}")
    # x & -x isolates the lowest set bit
    lowest_bit = x & -x
    return lowest_bit.bit_length() - 1


def set_bit(x: int, index: int) -> int:
    """Set bit at given index (0-based from LSB)."""
    return x | (1 << index)


def clear_bit(x: int, index: int) -> int:
    """Clear bit at given index (0-based from LSB)."""
    return x & ~(1 << index)


def check_bit(x: int, index: int) -> bool:
    """Check if bit at given index is set."""
    return bool(x & (1 << index))


# Alias for backwards compatibility
test_bit = check_bit

# ============================================================================
# OPTIMIZED FAST-PATH FUNCTIONS
# ============================================================================

def mssb_index_fast(x: int) -> int:
    """
    Fast MSSB using LUT for small values (≤64 bits).
    Falls back to bit_length() for larger integers.
    
    No error checking - caller must ensure x > 0.
    """
    # Fast path for values fitting in 64 bits (most common case)
    if x <= 0xFFFFFFFFFFFFFFFF:
        # Check each byte from most significant
        if x > 0xFFFFFFFF:
            if x > 0xFFFFFFFFFFFF:
                if x > 0xFFFFFFFFFFFFFF:
                    return 56 + _MSSB_LUT[(x >> 56) & 0xFF]
                return 48 + _MSSB_LUT[(x >> 48) & 0xFF]
            if x > 0xFFFFFFFFFF:
                return 40 + _MSSB_LUT[(x >> 40) & 0xFF]
            return 32 + _MSSB_LUT[(x >> 32) & 0xFF]
        if x > 0xFFFF:
            if x > 0xFFFFFF:
                return 24 + _MSSB_LUT[(x >> 24) & 0xFF]
            return 16 + _MSSB_LUT[(x >> 16) & 0xFF]
        if x > 0xFF:
            return 8 + _MSSB_LUT[(x >> 8) & 0xFF]
        return _MSSB_LUT[x]
    # Fallback for arbitrary precision integers
    return x.bit_length() - 1


def lssb_index_fast(x: int) -> int:
    """
    Fast LSSB using LUT for small values.
    No error checking - caller must ensure x > 0.
    """
    # Check each byte from least significant
    b = x & 0xFF
    if b:
        return _LSSB_LUT[b]
    b = (x >> 8) & 0xFF
    if b:
        return 8 + _LSSB_LUT[b]
    b = (x >> 16) & 0xFF
    if b:
        return 16 + _LSSB_LUT[b]
    b = (x >> 24) & 0xFF
    if b:
        return 24 + _LSSB_LUT[b]
    b = (x >> 32) & 0xFF
    if b:
        return 32 + _LSSB_LUT[b]
    b = (x >> 40) & 0xFF
    if b:
        return 40 + _LSSB_LUT[b]
    b = (x >> 48) & 0xFF
    if b:
        return 48 + _LSSB_LUT[b]
    b = (x >> 56) & 0xFF
    if b:
        return 56 + _LSSB_LUT[b]
    # Fallback for arbitrary precision
    lowest_bit = x & -x
    return lowest_bit.bit_length() - 1


def popcount(x: int) -> int:
    """Count the number of set bits in x."""
    if x < 0:
        raise ValueError("popcount requires non-negative integer")
    count = 0
    while x:
        count += _POPCOUNT_LUT[x & 0xFF]
        x >>= 8
    return count


# ============================================================================
# BATCH OPERATIONS FOR PERFORMANCE
# ============================================================================

def set_bits_batch(x: int, indices: list) -> int:
    """Set multiple bits at once."""
    mask = 0
    for idx in indices:
        mask |= (1 << idx)
    return x | mask


def clear_bits_batch(x: int, indices: list) -> int:
    """Clear multiple bits at once."""
    mask = 0
    for idx in indices:
        mask |= (1 << idx)
    return x & ~mask