import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_set_edge_rise_sends_command_from_manual():
    # Manual example: "edge 5 r".
    tia, fake = make_tia("OK")
    tia.set_edge(5, "rise")
    assert fake.sent == ["edge 5 r"]


def test_set_edge_default_is_rise():
    tia, fake = make_tia("OK")
    tia.set_edge(5)
    assert fake.sent == ["edge 5 r"]


def test_set_edge_fall():
    tia, fake = make_tia("OK")
    tia.set_edge(10, "fall")
    assert fake.sent == ["edge 10 f"]


def test_set_edge_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_edge(1, "fall")


@pytest.mark.parametrize("channel", [0, 11])
def test_set_edge_bad_channel_sends_nothing(channel):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_edge(channel, "rise")
    assert fake.sent == []


# Anything other than exactly "rise" or "fall" is refused,
# e.g. the raw letters, other spellings, a bool.
@pytest.mark.parametrize("edge", ["r", "f", "Rise", "rising", "falling", "", True, None])
def test_set_edge_bad_edge_sends_nothing(edge):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_edge(1, edge)
    assert fake.sent == []
