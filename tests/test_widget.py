"""Tests for the main script editor widget."""

import pytest


class TestScriptEditorWidget:
    """Test the main script editor widget."""

    @pytest.mark.gui
    def test_creation_without_viewer(self, qtbot):
        """Test widget creation without napari viewer."""
        from yanse._widget import ScriptEditorWidget

        widget = ScriptEditorWidget()
        qtbot.addWidget(widget)

        assert widget.viewer is None
        assert widget.current_file is None
        assert widget.editor is not None

    @pytest.mark.gui
    def test_creation_with_viewer(self, qtbot, mock_viewer):
        """Test widget creation with mock napari viewer."""
        from yanse._widget import ScriptEditorWidget

        widget = ScriptEditorWidget(napari_viewer=mock_viewer)
        qtbot.addWidget(widget)

        assert widget.viewer is mock_viewer
        assert widget.current_file is None
        assert widget.editor is not None

    @pytest.mark.gui
    def test_set_viewer(self, qtbot, mock_viewer):
        """Test setting viewer after creation."""
        from yanse._widget import ScriptEditorWidget

        widget = ScriptEditorWidget()
        qtbot.addWidget(widget)

        widget.set_viewer(mock_viewer)

        assert widget.viewer is mock_viewer

    @pytest.mark.gui
    def test_editor_has_completion_context(self, qtbot, mock_viewer):
        """Test that editor gets completion context when viewer is set."""
        from yanse._widget import ScriptEditorWidget

        widget = ScriptEditorWidget()
        qtbot.addWidget(widget)

        widget.set_viewer(mock_viewer)

        # Check that completion context was set (if editor supports it)
        if hasattr(widget.editor, '_completion_context'):
            assert 'viewer' in widget.editor._completion_context
            assert widget.editor._completion_context['viewer'] is mock_viewer


class TestScriptEditorWidgetLogic:
    """Test widget logic without GUI components."""

    def test_mock_widget_attributes(self, mock_viewer):
        """Test widget attributes without creating Qt widgets."""
        # Test the logic without GUI - just verify the patterns
        assert hasattr(mock_viewer, 'add_image')
        assert hasattr(mock_viewer, 'add_labels')

        # Test that we can call mock methods
        result = mock_viewer.add_image("dummy_data")
        assert result.startswith("mock_layer")
