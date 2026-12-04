import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_get_data_count_sends_command_and_returns_number():
    tia, fake = make_tia("100")
    count = tia.get_data_count()
    assert fake.sent == ["dataCnt"]
    assert count == 100


def test_get_data_count_zero():
    tia, fake = make_tia("0")
    assert tia.get_data_count() == 0


# Replies that are not a whole number of 0 or more: each must give
# DeviceError, never a wrong count.
@pytest.mark.parametrize("reply", ["ERROR", "OK", "", "12.5", "-1", "abc", "1e3"])
def test_get_data_count_bad_reply_raises_device_error(reply):
    tia, fake = make_tia(reply)
    with pytest.raises(DeviceError):
        tia.get_data_count()
