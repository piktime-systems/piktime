"""Decoding of TIA V110 timestamps (96-bit words).

This module does not talk to the device. It only turns the data read
by TIA.read_timestamps into numbers, so it can also be used on data
saved earlier.
"""

from dataclasses import dataclass

CLOCK_HZ = 550_000_000  # main clock of the TIA, 550 MHz
TDC_STEPS = 2**14  # the TDC splits one clock period into 2^14 steps

# Manual v1.4, chapter 4, Table 2. Bits are numbered from 1 (lowest)
# to 96 (highest). The table gives Q as bits 90-60, but bit 60 is also
# in the reserved field 60-57. Only Q = 90-61 makes the fields add up
# to 96 bits (14 + 42 + 4 + 30 + 2 + 4), so we use that.
# To be checked on a real TIA.
#
#   field         bits     width
#   TDC           14-1     14
#   N (periods)   56-15    42
#   reserved      60-57     4
#   Q (pulses)    90-61    30
#   reserved      92-91     2
#   channel       96-93     4


@dataclass
class Timestamp:
    """One timestamp from the TIA.

    channel: input number the pulse came on

    periods: number of 550 MHz clock periods (N)

    tdc:     fraction of one clock period, 0 to 16383 (2^14 - 1)

    pulses:  pulses on this input since the previous timestamp
             that did not get their own timestamp (Q)
    """

    channel: int
    periods: int
    tdc: int
    pulses: int

    def seconds(self) -> float:
        """Return the time of this timestamp in seconds.

        Formula from the manual: (N + TDC / 2^14) / 550 MHz.
        """
        return (self.periods + self.tdc / TDC_STEPS) / CLOCK_HZ


def _bits(word: int, low: int, high: int) -> int:
    """Return bits low..high of word (numbered from 1, both included)."""
    # Like in C: shift the field down to bit 0, then mask its width.
    width = high - low + 1
    mask = (1 << width) - 1
    return (word >> (low - 1)) & mask


def decode_word(word: int) -> Timestamp:
    """Split one 96-bit timestamp word into its fields.

    Raises ValueError if word does not fit in 96 bits.
    """
    if word < 0 or word >= 2**96:
        raise ValueError(f"word must fit in 96 bits, got {word:#x}")

    return Timestamp(
        channel=_bits(word, 93, 96),
        periods=_bits(word, 15, 56),
        tdc=_bits(word, 1, 14),
        pulses=_bits(word, 61, 90),
    )


def decode_hex(text: str) -> Timestamp:
    """Decode one timestamp given as 24 hexadecimal characters.

    This is the format of "dataRd hex", e.g. "A000000000000000000F4001".

    Raises ValueError if text is not exactly 24 hexadecimal characters.
    """
    # Checked by hand, because int(text, 16) would also accept
    # things like "+1", " 1" or "1_0".
    if len(text) != 24:
        raise ValueError(f"expected 24 hex characters, got {len(text)}: {text!r}")
    for char in text:
        if char not in "0123456789abcdefABCDEF":
            raise ValueError(f"not a hex character {char!r} in {text!r}")

    return decode_word(int(text, 16))
