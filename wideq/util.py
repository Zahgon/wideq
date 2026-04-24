from typing import TypeVar

from .client import Device, DeviceType


T = TypeVar("T", bound=Device)


def lookup_enum(attr: str, data: dict, device: T):
    """Looks up an enum value for the provided attr.

    :param attr: The attribute to lookup in the enum.
    :param data: The JSON data from the API.
    :param device: A sub-class instance of a Device.
    :returns: The enum value.
    """
    raise NotImplementedError


def lookup_reference(attr: str, data: dict, device: T) -> str:
    """Look up a reference value for the provided attribute.

    :param attr: The attribute to find the value for.
    :param data: The JSON data from the API.
    :param device: A sub-class instance of a Device.
    :returns: The looked up value.
    """
    raise NotImplementedError


def device_classes():
    """The mapping of every Device subclass related to the DeviceType enum"""
    pass
