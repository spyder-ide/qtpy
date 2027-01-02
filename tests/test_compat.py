"""Test the compat module."""

import sys

import pytest
from packaging import version

from qtpy import PYQT5, PYQT_VERSION, QtWidgets, compat
from qtpy.QtCore import QSize, QTimer
from qtpy.QtGui import QFont, QImage
from tests.utils import not_using_conda


@pytest.mark.skipif(
    (
        (sys.version_info.major == 3 and sys.version_info.minor == 7)
        and sys.platform.startswith("win")
        and not not_using_conda()
    ),
    reason="sip not included in Python3.7 on Windows",
)
def test_isalive(qtbot):
    """Test compat.isalive"""
    test_widget = QtWidgets.QWidget()
    assert compat.isalive(test_widget) is True
    with qtbot.waitSignal(test_widget.destroyed):
        test_widget.deleteLater()
    assert compat.isalive(test_widget) is False


def test_getenumasint():
    """Test compat.getenumasint"""
    if PYQT5 and version.parse(PYQT_VERSION) <= version.parse("5.9.2"):
        assert compat.getenumasint(QtWidgets.QSizePolicy.Maximum) == 4
    else:
        assert compat.getenumasint(QtWidgets.QSizePolicy.Policy.Maximum) == 4
    assert compat.getenumasint(5) == 5


def test_getenumfromint():
    """Test compat.getenumfromint"""
    enum_value = compat.getenumfromint(QtWidgets.QSizePolicy.Policy, 7)
    if PYQT5 and version.parse(PYQT_VERSION) <= version.parse("5.9.2"):
        assert enum_value == QtWidgets.QSizePolicy.Expanding
    else:
        assert enum_value == QtWidgets.QSizePolicy.Policy.Expanding


def test_getimagebytes(qtbot):
    """Test compat.getimagebytes"""
    image = QImage(QSize(100, 100), QImage.Format_RGB32)
    _bytes = compat.getimagebytes(image)
    assert len(_bytes) == 100 * 100 * 4


@pytest.mark.parametrize(
    ("wrapper", "dialog_method"),
    [
        (compat.getopenfilename, "getOpenFileName"),
        (compat.getopenfilenames, "getOpenFileNames"),
        (compat.getsavefilename, "getSaveFileName"),
    ],
)
def test_qfiledialog_wrapper_restores_stdout_on_error(
    monkeypatch,
    wrapper,
    dialog_method,
):
    """Restore stdout/stderr on Windows even when the dialog raises.

    The wrappers set both streams to None around the QFileDialog call
    on Windows; without restoring them after an error, all later
    output in the process is silently swallowed.
    """

    def raise_error(*args):
        msg = "dialog failed"
        raise RuntimeError(msg)

    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(
        compat.QFileDialog,
        dialog_method,
        staticmethod(raise_error),
    )
    stdout, stderr = sys.stdout, sys.stderr
    with pytest.raises(RuntimeError, match="dialog failed"):
        wrapper()
    assert sys.stdout is stdout
    assert sys.stderr is stderr


@pytest.mark.parametrize("accepted", [False, True])
def test_getfont(qtbot, accepted):
    """Return (font, accepted) for a real dialog on every binding."""
    getfont = compat.getfont
    initial = QFont("Arial", 12)

    def finish_dialog():
        dialog = QtWidgets.QApplication.activeModalWidget()
        assert isinstance(dialog, QtWidgets.QFontDialog)
        assert dialog.windowTitle() == "Choose font"
        if accepted:
            dialog.accept()
        else:
            dialog.reject()

    QTimer.singleShot(0, finish_dialog)
    font, ok = getfont(
        initial,
        None,
        "Choose font",
        QtWidgets.QFontDialog.DontUseNativeDialog,
    )
    assert isinstance(font, QFont)
    assert ok is accepted
