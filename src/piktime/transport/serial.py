"""USB transport: text commands over the FTDI virtual COM port (VCP)."""

import serial

from piktime.errors import DeviceTimeout

BAUDRATE = 115200  # fixed in the TIA V110 firmware (manual v1.4, section 3.1)
LINE_END = b"\r\n"  # the device ends every response line with \r\n


class SerialTransport:
    """Send one text line to the device and read text lines back."""

    def __init__(self, port: str, timeout: float = 1.0) -> None:
        # serial_for_url accepts real ports ("COM3", "/dev/ttyUSB0")
        # and test ports such as "loop://" (everything written is read back).
        self._serial = serial.serial_for_url(
            port,
            baudrate=BAUDRATE,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=timeout,
        )

    def write_line(self, text: str) -> None:
        # Drop leftovers of an earlier answer so they are not
        # mistaken for the answer to this command.
        self._serial.reset_input_buffer()
        self._serial.write(text.encode("ascii") + LINE_END)

    def read_line(self) -> str:
        raw = self._serial.read_until(LINE_END)
        if not raw.endswith(LINE_END):
            raise DeviceTimeout(
                f"no complete line within {self._serial.timeout} s, got {raw!r}"
            )
        return raw[: -len(LINE_END)].decode("ascii")

    def close(self) -> None:
        self._serial.close()

    def __enter__(self) -> "SerialTransport":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
