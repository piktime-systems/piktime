import pytest

from piktime.errors import DeviceTimeout
from piktime.transport import SerialTransport


def test_line_goes_out_with_crlf_and_comes_back_without_it():
    # loop:// sends back every byte we write, like a cable from TX to RX.
    with SerialTransport("loop://") as t:
        t._serial.write(b"OK\r\n")  # pretend the device answered
        assert t.read_line() == "OK"


def test_write_line_appends_crlf():
    with SerialTransport("loop://") as t:
        t.write_line("getThresh 1")
        assert t._serial.read(13) == b"getThresh 1\r\n"


def test_no_answer_raises_device_timeout():
    with SerialTransport("loop://", timeout=0.05) as t:
        with pytest.raises(DeviceTimeout):
            t.read_line()


def test_half_line_raises_device_timeout():
    with SerialTransport("loop://", timeout=0.05) as t:
        t._serial.write(b"0.5")  # no \r\n at the end
        with pytest.raises(DeviceTimeout):
            t.read_line()
