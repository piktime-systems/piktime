import socket

import pytest

from piktime.errors import DeviceTimeout
from piktime.transport import UdpTransport


@pytest.fixture
def fake_device():
    """A UDP socket on this computer that plays the role of the TIA."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))  # port 0 = let the OS pick a free port
    sock.settimeout(1.0)
    yield sock
    sock.close()


def connect_to(fake_device, timeout=1.0):
    host, port = fake_device.getsockname()
    return UdpTransport(host, port=port, timeout=timeout)


def answer(fake_device, transport, data):
    """Send bytes from the fake device to our transport."""
    fake_device.sendto(data, transport._sock.getsockname())


def test_write_line_sends_text_with_crlf(fake_device):
    with connect_to(fake_device) as t:
        t.write_line("getThresh 1")
        data, _ = fake_device.recvfrom(1024)
        assert data == b"getThresh 1\r\n"


def test_read_line_returns_text_without_crlf(fake_device):
    with connect_to(fake_device) as t:
        answer(fake_device, t, b"OK\r\n")
        assert t.read_line() == "OK"


def test_two_lines_in_one_datagram(fake_device):
    with connect_to(fake_device) as t:
        answer(fake_device, t, b"0.50\r\nOK\r\n")
        assert t.read_line() == "0.50"
        assert t.read_line() == "OK"


def test_one_line_split_over_two_datagrams(fake_device):
    with connect_to(fake_device) as t:
        answer(fake_device, t, b"0.")
        answer(fake_device, t, b"50\r\n")
        assert t.read_line() == "0.50"


def test_old_answer_is_dropped_before_new_command(fake_device):
    with connect_to(fake_device) as t:
        answer(fake_device, t, b"stale\r\n")
        t.write_line("getThresh 1")
        answer(fake_device, t, b"0.50\r\n")
        assert t.read_line() == "0.50"


def test_no_answer_raises_device_timeout(fake_device):
    with connect_to(fake_device, timeout=0.05) as t:
        with pytest.raises(DeviceTimeout):
            t.read_line()


def test_half_line_raises_device_timeout(fake_device):
    with connect_to(fake_device, timeout=0.05) as t:
        answer(fake_device, t, b"0.5")
        with pytest.raises(DeviceTimeout):
            t.read_line()
