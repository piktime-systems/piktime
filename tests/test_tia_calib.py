import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_calib_sends_command_from_manual():
    # Manual syntax: "calib", no arguments.
    tia, fake = make_tia("OK")
    tia.calib()
    assert fake.sent == ["calib"]


def test_calib_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.calib()
