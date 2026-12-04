import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_set_time_interval_mode_sends_command_from_manual():
    # Manual example: "measModeTI 1 2 3".
    tia, fake = make_tia("OK")
    tia.set_time_interval_mode(1, [2, 3])
    assert fake.sent == ["measModeTI 1 2 3"]


def test_set_time_interval_mode_keeps_order_of_stops():
    # Stops are sent as given, not sorted.
    tia, fake = make_tia("OK")
    tia.set_time_interval_mode(5, [9, 2, 7])
    assert fake.sent == ["measModeTI 5 9 2 7"]


def test_set_time_interval_mode_all_nine_stops():
    tia, fake = make_tia("OK")
    tia.set_time_interval_mode(10, [1, 2, 3, 4, 5, 6, 7, 8, 9])
    assert fake.sent == ["measModeTI 10 1 2 3 4 5 6 7 8 9"]


def test_set_time_interval_mode_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_time_interval_mode(1, [2])


# Each bad call must give ValueError and send nothing.
@pytest.mark.parametrize(
    "reference, stops",
    [
        (0, [2]),  # reference below 1
        (11, [2]),  # reference above 10
        (1, []),  # no stops
        (1, [0]),  # stop below 1
        (1, [11]),  # stop above 10
        (1, [1, 2]),  # reference is also a stop
        (1, [2, 2]),  # repeated stop
        (1, [2, 3, 2]),  # repeated stop, not next to each other
        (1, [2, 3, 4, 5, 6, 7, 8, 9, 10, 2]),  # 10 stops
    ],
)
def test_set_time_interval_mode_bad_input_sends_nothing(reference, stops):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_time_interval_mode(reference, stops)
    assert fake.sent == []
