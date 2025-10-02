"""Pytest configuration and fixtures."""

import pytest


@pytest.fixture
def mock_viewer():
    """Create a mock napari viewer for testing."""
    class MockViewer:
        """Mock napari viewer with basic attributes."""
        def __init__(self):
            self.layers = []

        def add_image(self, data, **kwargs):
            return f"mock_layer_{len(self.layers)}"

        def add_labels(self, data, **kwargs):
            return f"mock_labels_{len(self.layers)}"

    return MockViewer()


# Skip GUI tests if running headless or if Qt is not available
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "gui: mark test as requiring GUI (may be skipped in headless env)"
    )
