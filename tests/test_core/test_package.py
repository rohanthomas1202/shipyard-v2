"""Smoke test to verify shipyard package is importable."""


def test_shipyard_version():
    """Verify shipyard package imports and has a version."""
    import shipyard

    assert shipyard.__version__ == "0.1.0"
