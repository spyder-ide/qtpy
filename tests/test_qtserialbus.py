"""Test QtSerialBus."""

import pytest

from qtpy import (
    PYSIDE6,
    PYSIDE_VERSION,
    _parse_version,
)
from tests.utils import not_using_conda


@pytest.mark.skipif(
    not (
        PYSIDE6
        and _parse_version(PYSIDE_VERSION) >= _parse_version("6.5")
        and not_using_conda()
    ),
    reason="Only available for PySide6 >= 6.5 on PyPI",
)
def test_qtserialbus():
    """Test the qtpy.QtSerialBus namespace"""
    from qtpy import QtSerialBus

    assert QtSerialBus.QCanBus is not None
    assert QtSerialBus.QCanBusDevice is not None
    assert QtSerialBus.QCanBusDeviceInfo is not None
    assert QtSerialBus.QModbusClient is not None
    assert QtSerialBus.QModbusServer is not None
    assert QtSerialBus.QModbusDevice is not None
