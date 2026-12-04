import pytest

from piktime.devices.tia_timestamp import (
    CLOCK_HZ,
    Timestamp,
    decode_hex,
    decode_word,
)


def make_word(channel, pulses, periods, tdc):
    """Build a 96-bit word from fields, the way the manual's Table 2 lays them out."""
    # Bit 1 is the lowest. Shift each field to its first bit (minus 1).
    return (channel << 92) | (pulses << 60) | (periods << 14) | tdc


def test_decode_word_splits_all_fields():
    word = make_word(channel=7, pulses=12345, periods=987654321, tdc=4321)
    ts = decode_word(word)
    assert ts == Timestamp(channel=7, periods=987654321, tdc=4321, pulses=12345)


def test_decode_word_largest_values_do_not_spill_into_neighbours():
    # Every field full of ones; reserved bits stay 0.
    word = make_word(channel=15, pulses=2**30 - 1, periods=2**42 - 1, tdc=2**14 - 1)
    ts = decode_word(word)
    assert ts.channel == 15
    assert ts.pulses == 2**30 - 1
    assert ts.periods == 2**42 - 1
    assert ts.tdc == 2**14 - 1


def test_decode_word_ignores_reserved_bits():
    # Reserved bits 57-60 and 91-92 set to 1 must not change any field.
    reserved = (0b1111 << 56) | (0b11 << 90)
    word = make_word(channel=3, pulses=5, periods=100, tdc=200) | reserved
    ts = decode_word(word)
    assert ts == Timestamp(channel=3, periods=100, tdc=200, pulses=5)


@pytest.mark.parametrize("word", [-1, 2**96])
def test_decode_word_outside_96_bits_raises(word):
    with pytest.raises(ValueError):
        decode_word(word)


def test_seconds_whole_periods():
    # 550 000 000 periods of 550 MHz = exactly 1 s.
    ts = Timestamp(channel=1, periods=CLOCK_HZ, tdc=0, pulses=0)
    assert ts.seconds() == 1.0


def test_seconds_half_period_from_tdc():
    # TDC = 2^13 is half a period: 0.5 / 550 MHz.
    ts = Timestamp(channel=1, periods=0, tdc=2**13, pulses=0)
    assert ts.seconds() == pytest.approx(0.5 / CLOCK_HZ)


def test_decode_hex_matches_decode_word():
    word = make_word(channel=10, pulses=1, periods=61, tdc=1)
    text = f"{word:024X}"  # 24 hex characters, upper case
    assert decode_hex(text) == decode_word(word)
    assert decode_hex(text.lower()) == decode_word(word)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "A" * 23,  # too short
        "A" * 25,  # too long
        "G" + "0" * 23,  # not hex
        "+" + "0" * 23,  # int() would accept a sign
        " " + "0" * 23,  # int() would accept a space
        "0x" + "0" * 22,  # prefix
    ],
)
def test_decode_hex_bad_text_raises(text):
    with pytest.raises(ValueError):
        decode_hex(text)
