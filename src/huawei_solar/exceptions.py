"""Exceptions from the Huawei Solar library."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from tmodbus.exceptions import InvalidResponseError, ServerDeviceBusyError


class HuaweiSolarException(Exception):  # noqa: N818
    """Base class for Huawei Solar exceptions."""


class DeviceDetectionError(HuaweiSolarException):
    """Failed to detect the type of the connected device."""


class EncodeError(HuaweiSolarException):
    """Encoding failed."""


class TimeOfUsePeriodsException(HuaweiSolarException):
    """Validation of TOU periods failed."""


class PeakPeriodsValidationError(Exception):
    """Validation of Peak Periods failed."""


class ConnectionException(HuaweiSolarException):
    """Exception connecting to device."""


class ReadException(HuaweiSolarException):
    """Exception reading register from device."""

    def __init__(self, *args: Any, modbus_exception_code: int | None = None, **kwargs: Any) -> None:  # noqa: ANN401
        """Create ReadException."""
        super().__init__(*args, **kwargs)
        self.modbus_exception_code = modbus_exception_code


class DecodeError(ReadException):
    """Decoding failed."""


def is_transient_read_error(err: ReadException) -> bool:
    """Return whether a failed read says nothing about whether the register exists.

    A busy device, or a reply that belonged to another request (a gateway that is out of step
    with its serial bus), can happen on any register. Setup code that probes for optional
    features must not take one of these as "feature not supported".
    """
    return err.modbus_exception_code == ServerDeviceBusyError.error_code or isinstance(
        err.__cause__, InvalidResponseError
    )


def raise_if_transient(err: ReadException) -> None:
    """Re-raise ``err`` if it is transient; see ``is_transient_read_error``."""
    if is_transient_read_error(err):
        raise err


@contextmanager
def suppress_unsupported_read() -> Iterator[None]:
    """Like ``suppress(ReadException)``, but let transient errors through.

    Used while probing optional registers during setup: a register the device rejects is
    treated as unsupported, but a busy or mismatched reply fails setup so it is retried, rather
    than leaving a feature switched off until the next restart.
    """
    try:
        yield
    except ReadException as err:
        raise_if_transient(err)


class UnexpectedResponseContent(HuaweiSolarException):
    """The response from the device contained unexpected content."""


class ConnectionInterruptedException(HuaweiSolarException):
    """Connection to the inverter was interrupted."""


class WriteException(HuaweiSolarException):
    """Exception writing register to device."""

    def __init__(self, *args: Any, modbus_exception_code: int | None = None, **kwargs: Any) -> None:  # noqa: ANN401
        """Create WriteException."""
        super().__init__(*args, **kwargs)
        self.modbus_exception_code = modbus_exception_code


class InvalidCredentials(HuaweiSolarException):
    """Logging in on the inverter failed."""


class UnsupportedDeviceException(HuaweiSolarException):
    """No bridge class is available for this device."""
