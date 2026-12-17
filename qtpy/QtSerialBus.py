# -----------------------------------------------------------------------------
# Copyright (c) 2023- QtPy contributors
#
# Released under the terms of the MIT License
# (see LICENSE.txt in the project root directory for details)
# -----------------------------------------------------------------------------

"""Provides QtSerialBus classes and functions."""

from . import (
    PYQT5,
    PYQT6,
    PYSIDE2,
    PYSIDE6,
    PYSIDE_VERSION,
    QtBindingMissingModuleError,
    _parse_version,
)

if PYQT5:
    from PyQt5.QtSerialBus import *
elif PYQT6:
    from PyQt6.QtSerialBus import *
elif PYSIDE2:
    from PySide2.QtSerialBus import *
elif PYSIDE6:
    if _parse_version(PYSIDE_VERSION) >= _parse_version("6.5"):
        from PySide6.QtSerialBus import *
    else:
        raise QtBindingMissingModuleError(name="QtSerialBus")
