"""Test QtSerialBus."""

import pytest

from qtpy import (
    PYSIDE6,
    PYSIDE_VERSION,
    QtBindingMissingModuleError,
    _parse_version,
)


@pytest.mark.skipif(
    not PYSIDE6 or _parse_version(PYSIDE_VERSION) >= _parse_version("6.5"),
    reason="Should be available with PySide6 >=6.5.",
)
def test_qtserialbus_pyside6_below_6_5():
    with pytest.raises(QtBindingMissingModuleError):
        from qtpy import QtSerialBus


@pytest.mark.skipif(
    PYSIDE6 and _parse_version(PYSIDE_VERSION) < _parse_version("6.5"),
    reason="Only available for PySide6 >= 6.5",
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
