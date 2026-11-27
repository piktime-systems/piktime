"""Ways of talking to a device: USB (serial) and Ethernet (UDP)."""

from piktime.transport.serial import SerialTransport
from piktime.transport.udp import UdpTransport

__all__ = ["SerialTransport", "UdpTransport"]
