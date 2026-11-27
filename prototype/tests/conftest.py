"""Pytest configuration: fresh in-memory storage for every test."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

import pytest
from storage.prototype_storage import storage


@pytest.fixture(autouse=True)
def clean_storage():
    storage.clear()
    yield
