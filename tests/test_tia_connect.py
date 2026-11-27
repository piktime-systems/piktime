import pytest

import piktime
from piktime.transport import SerialTransport, UdpTransport


def test_port_gives_serial_transport():
    with piktime.TIA(port="loop://") as tia:
        assert isinstance(tia._transport, SerialTransport)


def test_ip_gives_udp_transport():
    # UDP needs no device to answer just to create the socket.
    with piktime.TIA(ip="127.0.0.1") as tia:
        assert isinstance(tia._transport, UdpTransport)


def test_port_and_ip_together_is_an_error():
    with pytest.raises(ValueError):
        piktime.TIA(port="COM3", ip="192.168.1.50")


def test_neither_port_nor_ip_is_an_error():
    with pytest.raises(ValueError):
        piktime.TIA()


def test_positional_argument_is_an_error():
    # Must be written as port="COM3", so the code always says what it is.
    with pytest.raises(TypeError):
        piktime.TIA("COM3")
