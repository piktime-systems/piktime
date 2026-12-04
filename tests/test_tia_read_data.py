import pytest

import piktime
from piktime.devices.tia_timestamp import Timestamp
from piktime.errors import DeviceError
from test_tia_timestamp import make_word


class FakeLinesTransport:
    """Pretends to be a TIA that answers with several lines, in order."""

    def __init__(self, replies: list[str]) -> None:
        self.replies = replies
        self.sent = []  # every line written, in order

    def write_line(self, text: str) -> None:
        self.sent.append(text)

    def read_line(self) -> str:
        return self.replies.pop(0)

    def close(self) -> None:
        pass


def make_tia_lines(replies: list[str]):
    """A TIA whose transport answers with the given lines."""
    tia = piktime.TIA(port="loop://")
    tia._transport.close()
    fake = FakeLinesTransport(replies)
    tia._transport = fake
    return tia, fake


def hex_word(channel, pulses, periods, tdc):
    return f"{make_word(channel, pulses, periods, tdc):024X}"


# --- read_timestamps (dataRd) ---


def test_read_timestamps_sends_command_and_decodes_lines():
    lines = [hex_word(1, 0, 1000, 5), hex_word(2, 3, 2000, 7)]
    tia, fake = make_tia_lines(lines)
    timestamps = tia.read_timestamps(2)
    assert fake.sent == ["dataRd hex 2"]
    assert timestamps == [
        Timestamp(channel=1, periods=1000, tdc=5, pulses=0),
        Timestamp(channel=2, periods=2000, tdc=7, pulses=3),
    ]


def test_read_timestamps_bad_line_raises_device_error():
    tia, fake = make_tia_lines([hex_word(1, 0, 1000, 5), "ERROR"])
    with pytest.raises(DeviceError):
        tia.read_timestamps(2)


@pytest.mark.parametrize("count", [0, -1])
def test_read_timestamps_bad_count_sends_nothing(count):
    tia, fake = make_tia_lines([])
    with pytest.raises(ValueError):
        tia.read_timestamps(count)
    assert fake.sent == []


# --- read_time_intervals (tiRd) ---


def test_read_time_intervals_sends_command_and_returns_numbers():
    tia, fake = make_tia_lines(["1.5", "-2.25", "0"])
    intervals = tia.read_time_intervals(3)
    assert fake.sent == ["tiRd 3"]
    assert intervals == [1.5, -2.25, 0.0]


@pytest.mark.parametrize("bad", ["ERROR", "OK", "", "1.5 ns"])
def test_read_time_intervals_bad_line_raises_device_error(bad):
    tia, fake = make_tia_lines(["1.5", bad])
    with pytest.raises(DeviceError):
        tia.read_time_intervals(2)


@pytest.mark.parametrize("count", [0, -1])
def test_read_time_intervals_bad_count_sends_nothing(count):
    tia, fake = make_tia_lines([])
    with pytest.raises(ValueError):
        tia.read_time_intervals(count)
    assert fake.sent == []
