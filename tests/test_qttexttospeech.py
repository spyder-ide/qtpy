import pytest

from qtpy import PYQT5, PYQT_VERSION, PYSIDE2, QT_VERSION, _parse_version


@pytest.mark.skipif(
    not (
        (PYQT5 and _parse_version(PYQT_VERSION) >= _parse_version("5.15.1"))
        or PYSIDE2
        or _parse_version(QT_VERSION) >= _parse_version("6.5")
    ),
    reason="Only available in certain Qt5/6 bindings (PyQt5 >= 5.15.1, PySide2 or PyQt6/PySide6 >= 6.5)",
)
def test_qttexttospeech():
    """Test the qtpy.QtTextToSpeech namespace."""
    from qtpy import QtTextToSpeech

    assert QtTextToSpeech.QTextToSpeech is not None
    assert QtTextToSpeech.QVoice is not None

    if PYSIDE2:
        assert QtTextToSpeech.QTextToSpeechEngine is not None
