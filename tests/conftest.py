"""pytest configuration for BBQ tests."""

import sys
import os

# Add src directory to path so tests can import bbq module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def pytest_collect_file(parent, file_path):
    """Only collect test files from the tests directory."""
    # Skip any file not in the tests directory
    tests_dir = os.path.dirname(__file__)
    if not str(file_path).startswith(tests_dir):
        return None


def pytest_ignore_collect(collection_path, config):
    """Ignore src directory for collection."""
    src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
    if str(collection_path).startswith(os.path.normpath(src_path)):
        return True
    return False
