# cython: language_level=3
# cython: boundscheck=False
# cython: wraparound=False
# cython: cdivision=True
"""
Cython-optimized bit operations for BBQ priority queue.

This module provides high-performance bit manipulation functions
using Cython's C-level optimizations.

To compile:
    cython -3 bitops_fast.pyx
    gcc -shared -pthread -fPIC -fwrapv -O3 -Wall \
        -fno-strict-aliasing -I/usr/include/python3.x \
        -o bitops_fast.so bitops_fast.c

Or use setup.py:
    python setup.py build_ext --inplace
"""

from libc.stdint cimport uint64_t, uint32_t, uint8_t

# ============================================================================
# LOOKUP TABLES (generated at module load time)
# ============================================================================

cdef uint8_t[256] _MSSB_LUT
cdef uint8_t[256] _LSSB_LUT
cdef uint8_t[256] _POPCOUNT_LUT

# Initialize LUTs
cdef int i
for i in range(256):
    # MSSB: Most Significant Set Bit (0-7, or 255 if 0)
    if i == 0:
        _MSSB_LUT[i] = 255
    else:
        _MSSB_LUT[i] = <uint8_t>(i.bit_length() - 1)
    
    # LSSB: Least Significant Set Bit
    if i == 0:
        _LSSB_LUT[i] = 255
    else:
        _LSSB_LUT[i] = <uint8_t>((i & -i).bit_length() - 1)
    
    # Popcount
    _POPCOUNT_LUT[i] = <uint8_t>bin(i).count('1')


# ============================================================================
# FAST BIT OPERATIONS
# ============================================================================

cpdef inline int mssb_index_cy(uint64_t x) nogil:
    """
    Find Most Significant Set Bit index (0-63).
    Returns -1 if x == 0.
    
    Uses byte-wise LUT for maximum speed.
    """
    cdef uint8_t b
    
    # Check bytes from most significant to least
    b = <uint8_t>((x >> 56) & 0xFF)
    if b:
        return 56 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 48) & 0xFF)
    if b:
        return 48 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 40) & 0xFF)
    if b:
        return 40 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 32) & 0xFF)
    if b:
        return 32 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 24) & 0xFF)
    if b:
        return 24 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 16) & 0xFF)
    if b:
        return 16 + _MSSB_LUT[b]
    
    b = <uint8_t>((x >> 8) & 0xFF)
    if b:
        return 8 + _MSSB_LUT[b]
    
    b = <uint8_t>(x & 0xFF)
    if b:
        return _MSSB_LUT[b]
    
    return -1


cpdef inline int lssb_index_cy(uint64_t x) nogil:
    """
    Find Least Significant Set Bit index (0-63).
    Returns -1 if x == 0.
    """
    cdef uint8_t b
    
    # Check bytes from least significant to most
    b = <uint8_t>(x & 0xFF)
    if b:
        return _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 8) & 0xFF)
    if b:
        return 8 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 16) & 0xFF)
    if b:
        return 16 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 24) & 0xFF)
    if b:
        return 24 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 32) & 0xFF)
    if b:
        return 32 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 40) & 0xFF)
    if b:
        return 40 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 48) & 0xFF)
    if b:
        return 48 + _LSSB_LUT[b]
    
    b = <uint8_t>((x >> 56) & 0xFF)
    if b:
        return 56 + _LSSB_LUT[b]
    
    return -1


cpdef inline uint64_t set_bit_cy(uint64_t x, int index) nogil:
    """Set bit at given index."""
    return x | (1ULL << index)


cpdef inline uint64_t clear_bit_cy(uint64_t x, int index) nogil:
    """Clear bit at given index."""
    return x & ~(1ULL << index)


cpdef inline bint test_bit_cy(uint64_t x, int index) nogil:
    """Test if bit at index is set."""
    return (x >> index) & 1


cpdef inline int popcount_cy(uint64_t x) nogil:
    """Count set bits in x."""
    cdef int count = 0
    while x:
        count += _POPCOUNT_LUT[x & 0xFF]
        x >>= 8
    return count


# ============================================================================
# PRIORITY PATH OPERATIONS
# ============================================================================

cpdef list priority_to_path_cy(int priority, int w, int D):
    """
    Convert priority to path of D digits in base w.
    
    This is a hot path in BBQ operations.
    """
    cdef list path = []
    cdef int p = priority
    cdef int i
    
    for i in range(D):
        path.append(p % w)
        p //= w
    
    path.reverse()
    return path


cpdef int path_to_priority_cy(list path, int w):
    """
    Convert path back to priority value.
    """
    cdef int priority = 0
    cdef int digit
    
    for digit in path:
        priority = priority * w + digit
    
    return priority


# ============================================================================
# PYTHON WRAPPER FUNCTIONS (for drop-in replacement)
# ============================================================================

def mssb_index(x):
    """Python wrapper for mssb_index_cy."""
    if x <= 0:
        raise ValueError(f"mssb_index requires x > 0, got {x}")
    return mssb_index_cy(x)


def lssb_index(x):
    """Python wrapper for lssb_index_cy."""
    if x <= 0:
        raise ValueError(f"lssb_index requires x > 0, got {x}")
    return lssb_index_cy(x)


def set_bit(x, index):
    """Python wrapper for set_bit_cy."""
    return set_bit_cy(x, index)


def clear_bit(x, index):
    """Python wrapper for clear_bit_cy."""
    return clear_bit_cy(x, index)


def check_bit(x, index):
    """Python wrapper for test_bit_cy."""
    return bool(test_bit_cy(x, index))


# Alias for compatibility
test_bit = check_bit
