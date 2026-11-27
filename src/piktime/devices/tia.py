"""TIA V110 multichannel time interval analyzer."""

from piktime.devices.base import Device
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
