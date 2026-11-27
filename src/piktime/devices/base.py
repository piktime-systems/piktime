"""Part shared by every PikTime device."""


class Device:
    """Holds the transport (USB or Ethernet) and closes it when done.

    A device class (TIA, later OSTT, OBA, TTS) inherits from this one.
    """

    def __init__(self, transport) -> None:
        # The transport is SerialTransport or UdpTransport. Both have the
        # same methods: write_line, read_line, close.
        self._transport = transport

    def close(self) -> None:
        self._transport.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
