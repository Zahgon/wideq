"""A high-level, convenient abstraction for interacting with the LG
SmartThinQ API for most use cases.
"""
import json
import enum
import logging
import requests
import base64
import re
from collections import namedtuple
from typing import Any, Dict, Generator, List, Optional

from . import core


#: Represents an unknown enum value.
_UNKNOWN = "Unknown"
LOGGER = logging.getLogger("wideq.client")


class Monitor(object):
    """A monitoring task for a device.

    This task is robust to some API-level failures. If the monitoring
    task expires, it attempts to start a new one automatically. This
    makes one `Monitor` object suitable for long-term monitoring.
    """

    def __init__(self, session: core.Session, device_id: str) -> None:
        raise NotImplementedError

    def start(self) -> None:
        pass

    def stop(self) -> None:
        pass

    def poll(self) -> Optional[bytes]:
        """Get the current status data (a bytestring) or None if the
        device is not yet ready.
        """
        pass

    @staticmethod
    def decode_json(data: bytes) -> Dict[str, Any]:
        """Decode a bytestring that encodes JSON status data."""
        pass

    def poll_json(self) -> Optional[Dict[str, Any]]:
        """For devices where status is reported via JSON data, get the
        decoded status result (or None if status is not available).
        """
        pass

    def __enter__(self) -> "Monitor":
        raise NotImplementedError

    def __exit__(self, type, value, tb) -> None:
        raise NotImplementedError


class Client(object):
    """A higher-level API wrapper that provides a session more easily
    and allows serialization of state.
    """

    def __init__(
        self,
        gateway: Optional[core.Gateway] = None,
        auth: Optional[core.Auth] = None,
        session: Optional[core.Session] = None,
        country: str = core.DEFAULT_COUNTRY,
        language: str = core.DEFAULT_LANGUAGE,
    ) -> None:
        # The three steps required to get access to call the API.
        raise NotImplementedError

    @property
    def gateway(self) -> core.Gateway:
        pass

    @property
    def auth(self) -> core.Auth:
        pass

    @property
    def session(self) -> core.Session:
        pass

    @property
    def devices(self) -> Generator["DeviceInfo", None, None]:
        """DeviceInfo objects describing the user's devices."""
        pass

    def get_device(self, device_id) -> Optional["DeviceInfo"]:
        """Look up a DeviceInfo object by device ID.

        Return None if the device does not exist.
        """
        pass

    def get_device_obj(self, device_id):
        """Look up a subclass of Device object by device ID.

        Return a Device instance if no subclass exists for the device type.
        Return None if the device does not exist.
        """
        pass

    @classmethod
    def load(cls, state: Dict[str, Any]) -> "Client":
        """Load a client from serialized state."""
        pass

    def dump(self) -> Dict[str, Any]:
        """Serialize the client state."""
        pass

    def refresh(self) -> None:
        pass

    @classmethod
    def from_token(
        cls, refresh_token, country=None, language=None
    ) -> "Client":
        """Construct a client using just a refresh token.

        This allows simpler state storage (e.g., for human-written
        configuration) but it is a little less efficient because we need
        to reload the gateway servers and restart the session.
        """
        pass

    def model_info(self, device: "DeviceInfo") -> "ModelInfo":
        """For a DeviceInfo object, get a ModelInfo object describing
        the model's capabilities.
        """
        pass


class DeviceType(enum.Enum):
    """The category of device."""

    REFRIGERATOR = 101
    KIMCHI_REFRIGERATOR = 102
    WATER_PURIFIER = 103
    WASHER = 201
    DRYER = 202
    STYLER = 203
    DISHWASHER = 204
    OVEN = 301
    MICROWAVE = 302
    COOKTOP = 303
    HOOD = 304
    AC = 401  # Includes heat pumps, etc., possibly all HVAC devices.
    AIR_PURIFIER = 402
    DEHUMIDIFIER = 403
    ROBOT_KING = 501  # Robotic vacuum cleaner?
    ARCH = 1001
    MISSG = 3001
    SENSOR = 3002
    SOLAR_SENSOR = 3102
    IOT_LIGHTING = 3003
    IOT_MOTION_SENSOR = 3004
    IOT_SMART_PLUG = 3005
    IOT_DUST_SENSOR = 3006
    EMS_AIR_STATION = 4001
    AIR_SENSOR = 4003


class DeviceInfo(object):
    """Details about a user's device.

    This is populated from a JSON dictionary provided by the API.
    """

    def __init__(self, data: Dict[str, Any]) -> None:
        raise NotImplementedError

    @property
    def model_id(self) -> str:
        pass

    @property
    def id(self) -> str:
        pass

    @property
    def model_info_url(self) -> str:
        pass

    @property
    def name(self) -> str:
        pass

    @property
    def type(self) -> DeviceType:
        """The kind of device, as a `DeviceType` value."""
        pass

    def load_model_info(self):
        """Load JSON data describing the model's capabilities."""
        pass


BitValue = namedtuple("BitValue", ["options"])
EnumValue = namedtuple("EnumValue", ["options"])
RangeValue = namedtuple("RangeValue", ["min", "max", "step"])
#: This is a value that is a reference to another key in the data that is at
#: the same level as the `Value` key.
ReferenceValue = namedtuple("ReferenceValue", ["reference"])
StringValue = namedtuple("StringValue", ["comment"])


class ModelInfo(object):
    """A description of a device model's capabilities."""

    def __init__(self, data):
        raise NotImplementedError

    def value(self, name: str):
        """Look up information about a value.

        :param name: The name to look up.
        :returns: One of (`BitValue`, `EnumValue`, `RangeValue`,
            `ReferenceValue`, `StringValue`).
        :raises ValueError: If an unsupported type is encountered.
        """
        raise NotImplementedError

    def default(self, name):
        """Get the default value, if it exists, for a given value."""
        pass

    def enum_value(self, key, name):
        """Look up the encoded value for a friendly enum name."""
        pass

    def enum_name(self, key, value):
        """Look up the friendly enum name for an encoded value."""
        raise NotImplementedError

    def reference_name(self, key: str, value: Any) -> Optional[str]:
        """Look up the friendly name for an encoded reference value.

        :param key: The referenced key.
        :param value: The value whose name we want to look up.
        :returns: The friendly name for the referenced value.  If no name
            can be found None will be returned.
        """
        raise NotImplementedError

    @property
    def binary_monitor_data(self):
        """Check that type of monitoring is BINARY(BYTE)."""
        pass

    def decode_monitor_binary(self, data):
        """Decode binary encoded status data."""
        pass

    def decode_monitor_json(self, data):
        """Decode a bytestring that encodes JSON status data."""
        pass

    def decode_monitor(self, data):
        """Decode  status data."""
        pass


class Device(object):
    """A higher-level interface to a specific device.

    Unlike `DeviceInfo`, which just stores data *about* a device,
    `Device` objects refer to their client and can perform operations
    regarding the device.
    """

    def __init__(self, client: Client, device: DeviceInfo):
        """Create a wrapper for a `DeviceInfo` object associated with a
        `Client`.
        """
        raise NotImplementedError

    def _set_control(self, key, value):
        """Set a device's control for `key` to `value`."""
        pass

    def _get_config(self, key):
        """Look up a device's configuration for a given value.

        The response is parsed as base64-encoded JSON.
        """
        pass

    def _get_control(self, key):
        """Look up a device's control value."""
        pass

    def monitor_start(self):
        """Start monitoring the device's status."""
        pass

    def monitor_stop(self):
        """Stop monitoring the device's status."""
        pass
