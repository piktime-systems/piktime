"""Exceptions raised by piktime."""


class PiktimeError(Exception):
    """Base class for all errors raised by piktime."""


class DeviceTimeout(PiktimeError):
    """The device did not send a complete response in time."""
