"""Shared fixtures for ecosystem property-based tests."""
import pytest
from pathlib import Path


@pytest.fixture(scope="session")
def kiro_root() -> Path:
    """Return the .kiro directory at the workspace root."""
    root = Path(__file__).parent.parent / ".kiro"
    assert root.is_dir(), f".kiro directory not found at {root}"
    return root
