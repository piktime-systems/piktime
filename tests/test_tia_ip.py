import pytest

from piktime.errors import DeviceError
from test_tia_threshold import make_tia


def test_get_ip_config_sends_command_and_returns_reply():
    tia, fake = make_tia("192.168.0.99")
    assert tia.get_ip_config() == "192.168.0.99"
    assert fake.sent == ["getIP"]


@pytest.mark.parametrize("reply", ["", "OK"])
def test_get_ip_config_empty_or_ok_raises_device_error(reply):
    tia, fake = make_tia(reply)
    with pytest.raises(DeviceError):
        tia.get_ip_config()


def test_set_ip_static_sends_command_from_manual():
    # Manual example, with its broken netmask fixed to 255.255.255.0.
    tia, fake = make_tia("OK")
    tia.set_ip_static("192.168.0.99", "255.255.255.0", "192.168.0.1", "8.8.8.8")
    assert fake.sent == ["setIP Static 192.168.0.99 255.255.255.0 192.168.0.1 8.8.8.8"]


def test_set_ip_static_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_ip_static("192.168.0.99", "255.255.255.0", "192.168.0.1", "8.8.8.8")


# Each bad address or mask must give ValueError and send nothing.
@pytest.mark.parametrize(
    "ip, netmask, gateway, dns",
    [
        ("192.168.0.256", "255.255.255.0", "192.168.0.1", "8.8.8.8"),  # 256
        ("192.168.0", "255.255.255.0", "192.168.0.1", "8.8.8.8"),  # 3 parts
        ("abc", "255.255.255.0", "192.168.0.1", "8.8.8.8"),
        ("192.168.0.99", "255.255.255.255.0", "192.168.0.1", "8.8.8.8"),  # manual typo
        ("192.168.0.99", "255.0.255.0", "192.168.0.1", "8.8.8.8"),  # holes in mask
        ("192.168.0.99", "255.255.255.0", "", "8.8.8.8"),  # empty gateway
        ("192.168.0.99", "255.255.255.0", "192.168.0.1", "dns.google"),  # name
    ],
)
def test_set_ip_static_bad_input_sends_nothing(ip, netmask, gateway, dns):
    tia, fake = make_tia("OK")
    with pytest.raises(ValueError):
        tia.set_ip_static(ip, netmask, gateway, dns)
    assert fake.sent == []


def test_set_ip_dhcp_sends_command():
    tia, fake = make_tia("OK")
    tia.set_ip_dhcp()
    assert fake.sent == ["setIP DHCP"]


def test_set_ip_dhcp_without_ok_raises_device_error():
    tia, fake = make_tia("ERROR")
    with pytest.raises(DeviceError):
        tia.set_ip_dhcp()
