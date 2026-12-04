import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_stop_measurement_sends_command_from_manual():
    # Manual: "measStop", no arguments.
    tia, fake = make_tia("OK")
    tia.stop_measurement()
    assert fake.sent == ["measStop"]


def test_stop_measurement_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.stop_measurement()
