"""Part shared by every PikTime device."""

from piktime.errors import DeviceError


class Device:
    """Holds the transport (USB or Ethernet) and closes it when done.

    A device class (TIA, later OSTT, OBA, TTS) inherits from this one.
    """

    def __init__(self, transport) -> None:
        # The transport is SerialTransport or UdpTransport. Both have the
        # same methods: write_line, read_line, close.
        self._transport = transport

    def _send_command(self, command: str) -> None:
        """Send a command that only answers with OK (e.g. setThresh).

        Manual v1.4, section 3.4: "Successful reception of a command by
        the device is acknowledged with the response OK."
        This is the one place where we rely on that. To be checked on a real TIA.
        """
        self._transport.write_line(command)
        reply = self._transport.read_line()
        if reply != "OK":
            raise DeviceError(f"command {command!r}: expected 'OK', got {reply!r}")

    def _query(self, command: str) -> str:
        """Send a command that answers with a value (e.g. getThresh 1).

        Returns the reply line as text, for the caller to convert
        (e.g. to float) and check.

        Assumption, to be checked on a real TIA: the answer is exactly
        one line with the value, without an OK line after it. If the
        device also sends OK, this is the one place to change.
        """
        self._transport.write_line(command)
        reply = self._transport.read_line()

        # An empty line is never a value.
        if reply == "":
            raise DeviceError(f"command {command!r}: got an empty reply")
        # OK alone means the device did not send the value we asked for.
        if reply == "OK":
            raise DeviceError(f"command {command!r}: expected a value, got only 'OK'")

        return reply

    def _query_lines(self, command: str, count: int) -> list[str]:
        """Send a command that answers with count lines (e.g. dataRd).

        Returns the lines as text, for the caller to convert and check.

        Assumption, to be checked on a real TIA: exactly count lines
        come back, one value per line, without an OK line after them.
        If the device ends with OK, this is the one place to change.
        """
        self._transport.write_line(command)

        lines = []
        for _ in range(count):
            lines.append(self._transport.read_line())

        return lines

    def close(self) -> None:
        self._transport.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
