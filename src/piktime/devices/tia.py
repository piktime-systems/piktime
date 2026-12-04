"""TIA V110 multichannel time interval analyzer."""

import ipaddress

from piktime.devices.base import Device
from piktime.devices.tia_timestamp import Timestamp, decode_hex
from piktime.errors import DeviceError
from piktime.transport import SerialTransport, UdpTransport


class TIA(Device):
    """TIA V110, connected by USB (port=...) or by Ethernet (ip=...).

    Examples:
        tia = TIA(port="COM3")          # Windows, USB
        tia = TIA(port="/dev/ttyUSB0")  # Linux, USB
        tia = TIA(ip="192.168.1.50")    # Ethernet
    """

    def __init__(
        self, *, port: str | None = None, ip: str | None = None, timeout: float = 1.0
    ) -> None:
        if port is not None and ip is not None:
            raise ValueError("give port or ip, not both")
        if port is None and ip is None:
            raise ValueError(
                "give port (e.g. port='COM3') or ip (e.g. ip='192.168.1.50')"
            )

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

    def set_edge(self, channel: int, edge: str = "rise") -> None:
        """Set the active edge of one input.

        A pulse on the input is detected on this edge.

        channel: input number, 1 to 10
        edge:    "rise" (rising edge, the default) or "fall" (falling edge)

        Raises ValueError if channel or edge is wrong
        (nothing is sent to the device then).
        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_edge(5)           # input 5 on the rising edge
            tia.set_edge(3, "fall")   # input 3 on the falling edge
        """
        if channel < 1 or channel > 10:
            raise ValueError(f"channel must be 1..10, got {channel}")

        # Manual v1.4, section 3.4: syntax "edge <n> <r|f>",
        # r = rising, f = falling. Example: "edge 5 r".
        if edge == "rise":
            letter = "r"
        elif edge == "fall":
            letter = "f"
        else:
            raise ValueError(f'edge must be "rise" or "fall", got {edge!r}')

        self._send_command(f"edge {channel} {letter}")

    def set_ref_clock(self, clock: str) -> None:
        """Choose the reference clock source.

        clock: "internal" (built-in OCXO) or "external"
               (10 MHz signal connected to the IN 10 MHz input)

        If "external" is chosen but no signal is connected, the TIA
        switches back to the internal clock by itself.
        After changing the clock, wait a few minutes and run a calibration.

        Raises ValueError if clock is wrong (nothing is sent to the device then).
        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_ref_clock("external")   # use the external 10 MHz
        """
        # Manual v1.4, section 3.4: syntax "setRefClk <int|ext>".
        # Example: "setRefClk ext".
        if clock == "internal":
            mode = "int"
        elif clock == "external":
            mode = "ext"
        else:
            raise ValueError(f'clock must be "internal" or "external", got {clock!r}')

        self._send_command(f"setRefClk {mode}")

    def get_ref_clock(self) -> str:
        """Return the reference clock source in use.

        Returns "internal" (built-in OCXO) or "external"
        (10 MHz signal on the IN 10 MHz input).

        Raises DeviceError if the device answers with something else.

        Example:
            clock = tia.get_ref_clock()   # e.g. "external"
        """
        # Manual v1.4, section 3.4: "getRefClk" returns "int" or "ext".
        # To be checked on a real TIA: after setRefClk ext without a
        # signal (automatic switch to internal), does this return "int"?
        clock = self._query("getRefClk")

        if clock == "int":
            mode = "internal"
        elif clock == "ext":
            mode = "external"
        else:
            raise DeviceError(f'getRefClk: expected "int" or "ext", got {clock!r}')

        return mode

    def calib(self) -> None:
        """Calibrate the measurement module.

        The TIA calibrates itself at power-on. Repeat the calibration
        from time to time, especially when the environment changes
        (e.g. temperature), and a few minutes after set_ref_clock.
        Calibration takes priority over a running measurement,
        so do not calibrate during a measurement.

        Raises DeviceError if the device does not confirm the command.

        Example:
            tia.calib()
        """
        # Manual v1.4, section 3.4: syntax "calib", no arguments.
        # Section 3.3 (GUI program): calibration "takes a few seconds".
        # To be checked on a real TIA: does OK come right away, or only
        # after the calibration ends? If only after, the default 1 s
        # timeout gives DeviceTimeout here and calib needs a longer one.
        self._send_command("calib")

    def reboot(self) -> None:
        """Restart the device.

        After the restart the TIA initializes and calibrates itself,
        which takes a moment; wait before sending the next command.

        Raises DeviceError if the device does not confirm the command.

        Example:
            tia.reboot()
        """
        # Manual v1.4, section 3.4: syntax "reboot", no arguments.
        # Section 3 (power-on): initialization with a preliminary
        # calibration, then the device is ready to connect.
        # To be checked on a real TIA:
        # - does OK come before the restart, or no reply at all
        #   (then this gives DeviceTimeout)?
        # - how long until it answers again, and does the USB port
        #   or the UDP link need to be reopened?
        # - are thresholds, edges and the reference clock kept?
        self._send_command("reboot")

    def set_time_interval_mode(self, reference: int, stops: list[int]) -> None:
        """Choose the inputs for time interval measurement.

        Time intervals are measured from the reference input to each
        stop input (stop minus reference). All these inputs are active,
        so their timestamps are collected too.

        reference: reference input number, 1 to 10

        stops:     list of 1 to 9 stop input numbers, each 1 to 10,
                   without repeats and without the reference input

        Raises ValueError if reference or stops are wrong
        (nothing is sent to the device then).
        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_time_interval_mode(1, [2, 3])   # 2 - 1 and 3 - 1
        """
        # Manual v1.4, section 3.4: syntax "measModeTI <ST> <SP1> ... <SP9>",
        # example "measModeTI 1 2 3". That ST is the reference comes from
        # the tiRd description: "difference between the stop channels
        # (SP1-SP9) and the reference channel (ST)".
        # To be checked on a real TIA: does it accept ST alone (no stops),
        # and does the order of the stops set the order of tiRd results?
        if reference < 1 or reference > 10:
            raise ValueError(f"reference must be 1..10, got {reference}")
        if len(stops) < 1 or len(stops) > 9:
            raise ValueError(f"give 1..9 stop inputs, got {len(stops)}")

        command = f"measModeTI {reference}"
        seen = []  # stop inputs checked so far
        for channel in stops:
            if channel < 1 or channel > 10:
                raise ValueError(f"stop input must be 1..10, got {channel}")
            if channel == reference:
                raise ValueError(f"input {channel} cannot be both reference and stop")
            if channel in seen:
                raise ValueError(f"stop input {channel} given twice")
            seen.append(channel)
            command += f" {channel}"

        self._send_command(command)

    def start_measurement(self, count: int = 0) -> None:
        """Start collecting timestamps on the active inputs.

        Choose the inputs first with set_time_interval_mode.

        count: how many timestamps to collect; 0 (the default) means
               collect without end, until stop_measurement

        Raises ValueError if count is below 0 (nothing is sent then).
        Raises DeviceError if the device does not confirm the command.

        Example:
            tia.start_measurement(100)   # collect 100 timestamps
            tia.start_measurement()      # collect until stopped
        """
        # Manual v1.4, section 3.4: syntax "measStart [n]", example
        # "measStart 100". n omitted or 0 means continuous acquisition.
        # We always send the number, also 0.
        # To be checked on a real TIA:
        # - is count the total over all active inputs, or per input?
        # - does OK come right away, or after count timestamps?
        # - what is the largest count (the manual gives no limit)?
        # - what happens without measModeTI set first?
        if count < 0:
            raise ValueError(f"count must be 0 or more, got {count}")

        self._send_command(f"measStart {count}")

    def stop_measurement(self) -> None:
        """Stop collecting timestamps.

        Use it to end a measurement started with start_measurement()
        (without end), or to end one early.

        Raises DeviceError if the device does not confirm the command.

        Example:
            tia.start_measurement()
            ...
            tia.stop_measurement()
        """
        # Manual v1.4, section 3.4: "measStop", no arguments, no example.
        # To be checked on a real TIA:
        # - are the collected timestamps kept, so dataRd/tiRd still read them?
        # - what is the reply when no measurement is running?
        self._send_command("measStop")

    def get_data_count(self) -> int:
        """Return how many timestamps have been collected.

        Useful during a measurement, to see how far it is, and before
        reading the data.

        Raises DeviceError if the device answers with something
        that is not a whole number of 0 or more.

        Example:
            n = tia.get_data_count()   # e.g. 100
        """
        # Manual v1.4, section 3.4: "dataCnt - Reading the number of
        # collected timestamps" (the manual has the typo "restimestamps").
        # No syntax line, no example, no reply format given.
        # To be checked on a real TIA:
        # - is the reply just the number (e.g. "100"), decimal, no OK after it?
        # - is it the count since measStart, or only the not yet read ones
        #   (does it go down after dataRd)?
        reply = self._query("dataCnt")

        # The reply must be a whole number, not e.g. "ERROR" or "12.5".
        try:
            count = int(reply)
        except ValueError:
            raise DeviceError(
                f"dataCnt: expected a whole number, got {reply!r}"
            ) from None

        if count < 0:
            raise DeviceError(f"dataCnt: expected 0 or more, got {count}")

        return count

    def get_ip_config(self) -> str:
        """Return the network configuration of the Ethernet port.

        Returns the reply as text, as the device sends it.

        Raises DeviceError if the reply is empty or only OK.

        Example:
            print(tia.get_ip_config())
        """
        # Manual v1.4, section 3.4: "getIP", no arguments, no reply format.
        # To be checked on a real TIA: is the reply one line or several
        # (IP, mask, gateway, DNS)? _query reads one line only. Once the
        # format is known, return the fields instead of plain text.
        return self._query("getIP")

    def set_ip_static(self, ip: str, netmask: str, gateway: str, dns: str) -> None:
        """Set a fixed network configuration of the Ethernet port.

        ip:      address of the TIA, e.g. "192.168.0.99"
        netmask: e.g. "255.255.255.0"
        gateway: e.g. "192.168.0.1"
        dns:     e.g. "8.8.8.8"

        Careful when connected by Ethernet: after the change the TIA
        is reached at the new address, so this connection may stop working.

        Raises ValueError if an address or the netmask is not valid
        (nothing is sent to the device then).
        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_ip_static("192.168.0.99", "255.255.255.0",
                              "192.168.0.1", "8.8.8.8")
        """
        # Manual v1.4, section 3.4: syntax
        # "setIP <Static|DHCP> <IPAddress> <IPNetmask> <IPGateway> <IPDNS>".
        # The manual example has a broken netmask "255.255.255.255.0".
        # To be checked on a real TIA: does the change apply at once,
        # or only after reboot?
        _check_ipv4("ip", ip)
        _check_netmask(netmask)
        _check_ipv4("gateway", gateway)
        _check_ipv4("dns", dns)

        self._send_command(f"setIP Static {ip} {netmask} {gateway} {dns}")

    def set_ip_dhcp(self) -> None:
        """Let the Ethernet port get its configuration from a DHCP server.

        Careful when connected by Ethernet: the TIA may get a new address,
        so this connection may stop working.

        Raises DeviceError if the device does not confirm the setting.

        Example:
            tia.set_ip_dhcp()
        """
        # Manual v1.4, section 3.4: syntax "setIP <Static|DHCP> <IPAddress>
        # <IPNetmask> <IPGateway> <IPDNS>", with all fields in <>.
        # To be checked on a real TIA: is "setIP DHCP" alone accepted,
        # or does it still want the four addresses?
        self._send_command("setIP DHCP")

    def read_timestamps(self, count: int) -> list[Timestamp]:
        """Read collected timestamps.

        count: how many timestamps to read, 1 or more; see
               get_data_count for how many are there

        Returns a list of Timestamp, each with the input number and the
        time (timestamp.seconds() gives it in seconds).

        Raises ValueError if count is below 1 (nothing is sent then).
        Raises DeviceError if a reply line is not a valid timestamp.

        Example:
            for ts in tia.read_timestamps(100):
                print(ts.channel, ts.seconds())
        """
        # Manual v1.4, section 3.4: syntax "dataRd [hex|raw] <n>",
        # example "dataRd 2 hex". We use hex: 24 hex characters per
        # timestamp, text that fits our line-based transports. The
        # default raw (12 binary bytes) could contain \r\n inside the data.
        # The manual's syntax line puts hex before n, the example after;
        # we follow the syntax line.
        # To be checked on a real TIA:
        # - "dataRd hex 2" or "dataRd 2 hex"?
        # - one timestamp per line, no OK at the end (see _query_lines)?
        # - what if count is more than get_data_count()?
        # - are read timestamps removed from the device memory?
        if count < 1:
            raise ValueError(f"count must be 1 or more, got {count}")

        lines = self._query_lines(f"dataRd hex {count}", count)

        timestamps = []
        for line in lines:
            try:
                timestamps.append(decode_hex(line))
            except ValueError as error:
                raise DeviceError(f"dataRd: {error}") from None

        return timestamps

    def read_time_intervals(self, count: int) -> list[float]:
        """Read time intervals between the stop inputs and the reference input.

        The inputs are chosen with set_time_interval_mode.

        count: how many time intervals to read, 1 or more

        Returns a list of numbers, as the device sends them.
        The unit is not known yet (to be checked on a real TIA).

        Raises ValueError if count is below 1 (nothing is sent then).
        Raises DeviceError if a reply line is not a number.

        Example:
            intervals = tia.read_time_intervals(100)
        """
        # Manual v1.4, section 3.4: syntax "tiRd <n>", example "tiRd 100".
        # "Time intervals are read as the difference between the stop
        # channels (SP1-SP9) and the reference channel (ST)".
        # The manual gives no reply format. To be checked on a real TIA:
        # - one interval per line? With several stops, one line per stop,
        #   or all stops on one line?
        # - the unit (s, ns, ps?) and whether it says which stop input
        # - no OK at the end (see _query_lines)?
        if count < 1:
            raise ValueError(f"count must be 1 or more, got {count}")

        lines = self._query_lines(f"tiRd {count}", count)

        intervals = []
        for line in lines:
            try:
                intervals.append(float(line))
            except ValueError:
                raise DeviceError(f"tiRd: expected a number, got {line!r}") from None

        return intervals


def _check_ipv4(name: str, address: str) -> None:
    """Raise ValueError if address is not an IPv4 address like 192.168.0.1."""
    try:
        ipaddress.IPv4Address(address)
    except ValueError:
        raise ValueError(f"{name} must be an IPv4 address, got {address!r}") from None


def _check_netmask(netmask: str) -> None:
    """Raise ValueError if netmask is not a valid mask like 255.255.255.0."""
    # IPv4Network accepts "0.0.0.0/<mask>" only if the mask is valid
    # (ones on the left, zeros on the right, e.g. not 255.0.255.0).
    try:
        ipaddress.IPv4Network(f"0.0.0.0/{netmask}")
    except ValueError:
        raise ValueError(f"netmask is not valid, got {netmask!r}") from None
