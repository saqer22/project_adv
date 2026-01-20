"""
Setup script for compiling Cython extensions.

Usage:
    python setup.py build_ext --inplace

This will compile the Cython .pyx files into C extensions
for maximum performance.
"""

from setuptools import setup, Extension
from Cython.Build import cythonize
import numpy as np

extensions = [
    Extension(
        "bbq.bitops_fast",
        sources=["src/bbq/bitops_fast.pyx"],
        extra_compile_args=["-O3", "-ffast-math"],
    ),
]

setup(
    name="bbq",
    version="1.0.0",
    description="BBQ - Bitmap-Based Priority Queue",
    author="Ahmad Saqer, Habeeb Karmi, Osama Abu Eid, Zakaria Nazzal",
    packages=["bbq"],
    package_dir={"bbq": "src/bbq"},
    ext_modules=cythonize(
        extensions,
        compiler_directives={
            "language_level": "3",
            "boundscheck": False,
            "wraparound": False,
            "cdivision": True,
        },
    ),
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": ["pytest", "cython"],
    },
)
