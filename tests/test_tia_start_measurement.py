import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_start_measurement_sends_command_from_manual():
    # Manual example: "measStart 100".
    tia, fake = make_tia("OK")
    tia.start_measurement(100)
    assert fake.sent == ["measStart 100"]


def test_start_measurement_default_is_continuous():
    # Manual: 0 means continuous acquisition; we always send the number.
    tia, fake = make_tia("OK")
    tia.start_measurement()
    assert fake.sent == ["measStart 0"]


def test_start_measurement_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.start_measurement(100)


@pytest.mark.parametrize("count", [-1, -100])
def test_start_measurement_negative_count_sends_nothing(count):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.start_measurement(count)
    assert fake.sent == []
