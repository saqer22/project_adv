"""
BBQ - Bitmap-based Priority Queue

A Python implementation of hierarchical bitmap-based priority queues
with FIFO ordering within each priority level.
"""

from .bbq_queue import BBQQueue, EmptyQueueError
from .baseline import BaselinePQ
from .index import HFFSIndex
from .bitops import mssb_index, lssb_index

__version__ = "1.0.0"
__all__ = [
    "BBQQueue",
    "EmptyQueueError", 
    "BaselinePQ",
    "HFFSIndex",
    "mssb_index",
    "lssb_index",
]
