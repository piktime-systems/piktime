import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_set_ref_clock_external_sends_command_from_manual():
    # Manual example: "setRefClk ext".
    tia, fake = make_tia("OK")
    tia.set_ref_clock("external")
    assert fake.sent == ["setRefClk ext"]


def test_set_ref_clock_internal():
    tia, fake = make_tia("OK")
    tia.set_ref_clock("internal")
    assert fake.sent == ["setRefClk int"]


def test_set_ref_clock_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_ref_clock("internal")


# Anything other than exactly "internal" or "external" is refused,
# e.g. the raw manual words, other spellings, None.
@pytest.mark.parametrize("clock", ["int", "ext", "Internal", "EXTERNAL", "", None])
def test_set_ref_clock_bad_clock_sends_nothing(clock):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_ref_clock(clock)
    assert fake.sent == []


def test_get_ref_clock_sends_command_and_returns_internal():
    tia, fake = make_tia("int")
    clock = tia.get_ref_clock()
    assert fake.sent == ["getRefClk"]
    assert clock == "internal"


def test_get_ref_clock_returns_external():
    tia, fake = make_tia("ext")
    assert tia.get_ref_clock() == "external"


# Replies that are not "int" or "ext": each must give DeviceError,
# never a wrong clock.
@pytest.mark.parametrize("reply", ["ERROR", "OK", "", "INT", "internal", "ext "])
def test_get_ref_clock_bad_reply_raises_device_error(reply):
    tia, fake = make_tia(reply)
    with pytest.raises(DeviceError):
        tia.get_ref_clock()
