"""Ethernet transport: text commands in UDP datagrams."""

import socket

from piktime.errors import DeviceTimeout

DEFAULT_PORT = 80  # TIA V110 listens for commands on UDP port 80 (manual v1.4, section 3.2)
LINE_END = b"\r\n"
MAX_DATAGRAM = 65535  # largest possible UDP datagram


class UdpTransport:
    """Send one text line to the device and read text lines back."""

    def __init__(self, host: str, port: int = DEFAULT_PORT, timeout: float = 1.0) -> None:
        self._timeout = timeout
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.settimeout(timeout)
        # UDP has no real connection. connect() only remembers the device
        # address and makes the OS drop datagrams that come from anyone else.
        self._sock.connect((host, port))
        # Bytes received but not yet returned as a line.
        self._buffer = b""

    def write_line(self, text: str) -> None:
        self._drop_leftovers()
        self._sock.send(text.encode("ascii") + LINE_END)

    def read_line(self) -> str:
        # One datagram may hold several lines, or only part of one,
        # so collect datagrams until a full line is in the buffer.
        while LINE_END not in self._buffer:
            try:
                self._buffer += self._sock.recv(MAX_DATAGRAM)
            except socket.timeout:
                raise DeviceTimeout(
                    f"no complete line within {self._timeout} s, "
                    f"got {self._buffer!r}"
                ) from None
        line, _, self._buffer = self._buffer.partition(LINE_END)
        return line.decode("ascii")

    def close(self) -> None:
        self._sock.close()

    def __enter__(self) -> "UdpTransport":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()

    def _drop_leftovers(self) -> None:
        # Same idea as reset_input_buffer() in the serial transport.
        self._buffer = b""
        self._sock.setblocking(False)
        try:
            while True:
                self._sock.recv(MAX_DATAGRAM)
        except BlockingIOError:
            pass  # nothing more waiting
        finally:
            # setblocking(False) wiped the timeout, so put it back.
            self._sock.settimeout(self._timeout)
