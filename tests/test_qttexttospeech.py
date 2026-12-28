import pytest

from qtpy import (
    PYQT5,
    PYSIDE2,
    QT_VERSION,
    QtBindingMissingModuleError,
    _parse_version,
)
from tests.utils import not_using_conda


@pytest.mark.skipif(
    PYQT5
    or PYSIDE2
    or (
        _parse_version(QT_VERSION) >= _parse_version("6.5")
        and not_using_conda()
    ),
    reason="Only missing on PyQt6/PySide6 < 6.5 on conda",
)
def test_qttexttospeech_missing():
    with pytest.raises(
        QtBindingMissingModuleError,
        match="The QtTextToSpeech module was not found.",
    ):
        from qtpy import QtTextToSpeech


@pytest.mark.skipif(
    not (
        PYQT5
        or PYSIDE2
        or (
            _parse_version(QT_VERSION) >= _parse_version("6.5")
            and not_using_conda()
        )
    ),
    reason="Only available in Qt5 and certain Qt6 bindings (PyQt5, PySide2 and PyQt6/PySide6 >= 6.5 on PyPI)",
)
def test_qttexttospeech():
    """Test the qtpy.QtTextToSpeech namespace."""
    from qtpy import QtTextToSpeech

    assert QtTextToSpeech.QTextToSpeech is not None
    assert QtTextToSpeech.QVoice is not None

    if PYSIDE2:
        assert QtTextToSpeech.QTextToSpeechEngine is not None
