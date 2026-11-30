import pytest

import piktime
from piktime.errors import DeviceError


class FakeTransport:
    """Pretends to be a TIA: remembers what was sent, returns a set reply."""

    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.sent = []  # every line written, in order

    def write_line(self, text: str) -> None:
        self.sent.append(text)

    def read_line(self) -> str:
        return self.reply

    def close(self) -> None:
        pass


def make_tia(reply: str):
    """A TIA whose transport is swapped for FakeTransport."""
    tia = piktime.TIA(port="loop://")
    tia._transport.close()  # close the real loop:// port we do not use
    fake = FakeTransport(reply)
    tia._transport = fake
    return tia, fake


def test_set_threshold_sends_command_from_manual():
    # Manual example: "setThresh 1 -0.5"; we always send two decimals.
    tia, fake = make_tia("OK")
    tia.set_threshold(1, -0.5)
    assert fake.sent == ["setThresh 1 -0.50"]


def test_set_threshold_rounds_to_two_decimals():
    tia, fake = make_tia("OK")
    tia.set_threshold(10, 1.234)
    assert fake.sent == ["setThresh 10 1.23"]


def test_set_threshold_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_threshold(1, 0.5)


@pytest.mark.parametrize("channel", [0, 11])
def test_set_threshold_bad_channel_sends_nothing(channel):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_threshold(channel, 0.5)
    assert fake.sent == []


@pytest.mark.parametrize("volts", [-5.01, 5.01])
def test_set_threshold_bad_volts_sends_nothing(volts):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_threshold(1, volts)
    assert fake.sent == []


def test_get_threshold_sends_command_and_returns_volts():
    tia, fake = make_tia("-0.50")
    volts = tia.get_threshold(3)
    assert fake.sent == ["getThresh 3"]
    assert volts == -0.5


@pytest.mark.parametrize("channel", [0, 11])
def test_get_threshold_bad_channel_sends_nothing(channel):
    tia, fake = make_tia("0.00")
    with pytest.raises(ValueError):
        tia.get_threshold(channel)
    assert fake.sent == []


# Replies that are not a threshold value: each must give DeviceError,
# never a wrong number.
@pytest.mark.parametrize("reply", ["ERROR", "OK", "", "7.00", "-0.50 V"])
def test_get_threshold_bad_reply_raises_device_error(reply):
    tia, fake = make_tia(reply)
    with pytest.raises(DeviceError):
        tia.get_threshold(1)
