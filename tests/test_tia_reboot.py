import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_reboot_sends_command_from_manual():
    # Manual syntax: "reboot", no arguments.
    tia, fake = make_tia("OK")
    tia.reboot()
    assert fake.sent == ["reboot"]


def test_reboot_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.reboot()
