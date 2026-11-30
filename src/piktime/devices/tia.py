"""TIA V110 multichannel time interval analyzer."""

from piktime.devices.base import Device
from piktime.errors import DeviceError
from piktime.transport import SerialTransport, UdpTransport


class TIA(Device):
    """TIA V110, connected by USB (port=...) or by Ethernet (ip=...).

    Examples:
        tia = TIA(port="COM3")          # Windows, USB
        tia = TIA(port="/dev/ttyUSB0")  # Linux, USB
        tia = TIA(ip="192.168.1.50")    # Ethernet
    """

    def __init__(self, *, port: str | None = None, ip: str | None = None,
                 timeout: float = 1.0) -> None:
        if port is not None and ip is not None:
            raise ValueError("give port or ip, not both")
        if port is None and ip is None:
            raise ValueError("give port (e.g. port='COM3') or ip (e.g. ip='192.168.1.50')")

        if port is not None:
            transport = SerialTransport(port, timeout=timeout)
        else:
            transport = UdpTransport(ip, timeout=timeout)

        # Hand the transport to Device.__init__, which stores it.
        super().__init__(transport)

    def set_threshold(self, channel: int, volts: float) -> None:
        """Set the comparator threshold of one input.

        A pulse on the input is detected when it crosses this voltage.

        channel: input number, 1 to 10
        volts:   threshold in volts, -5.00 to +5.00, rounded to 0.01 V

        Raises ValueError if channel or volts is out of range
        (nothing is sent to the device then).
        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_threshold(1, -0.5)   # input 1 at -0.5 V
        """
        if channel < 1 or channel > 10:
            raise ValueError(f"channel must be 1..10, got {channel}")
        # Range +-5 V: manual v1.4, input specification.
        if volts < -5.0 or volts > 5.0:
            raise ValueError(f"volts must be -5.0..5.0, got {volts}")

        # Manual v1.4, section 3.4: syntax "setThresh <n> <xx.xx>",
        # resolution up to two decimal places. We always send two,
        # e.g. "-0.50". To be checked on a real TIA that it accepts this.
        self._send_command(f"setThresh {channel} {volts:.2f}")

    def get_threshold(self, channel: int) -> float:
        """Return the comparator threshold of one input, in volts.

        channel: input number, 1 to 10

        Returns the threshold in volts, -5.00 to +5.00, with 0.01 V
        resolution.

        Raises ValueError if channel is out of range
        (nothing is sent to the device then).
        Raises DeviceError if the device answers with something
        that is not a threshold value.

        Example:
            volts = tia.get_threshold(3)   # e.g. -0.5
        """
        if channel < 1 or channel > 10:
            raise ValueError(f"channel must be 1..10, got {channel}")

        # Manual v1.4, section 3.4: "getThresh <n>", the value is
        # returned in volts with two decimal places. Exact reply format
        # (e.g. "-0.50" or "-0.50 V") to be checked on a real TIA.
        reply = self._query(f"getThresh {channel}")

        # The reply must be a number, not e.g. "ERROR".
        try:
            volts = float(reply)
        except ValueError:
            raise DeviceError(
                f"getThresh {channel}: expected a number in volts, got {reply!r}"
            ) from None

        # A number outside +-5 V cannot be a real threshold.
        if volts < -5.0 or volts > 5.0:
            raise DeviceError(
                f"getThresh {channel}: value {volts} V is outside -5.0..5.0"
            )

        return volts

