"""Smoke test to verify imports work."""

import ideonomy


def test_package_import():
    """Test that the package can be imported."""
    assert ideonomy.__version__ == "0.1.0"
