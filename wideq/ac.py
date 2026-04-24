"""A `Device` class representing air conditioning/climate devices.
"""
import enum

from .client import Device
from .util import lookup_enum
from .core import FailedRequestError, InvalidRequestError


class ACJetMode(enum.Enum):
    """JET mode puts your AC into highest cooling or dry or
    heat mode(for a certain amount of time) depending on what you choose

    This mode Overrides following setting:
    1. Vertical swing is set to @100
    2. Temperature gets set to 18 after jet mode turns off
    3. Fan speed is set to HIGH (@AC_MAIN_WIND_STRENGTH_HIGH_W)
    after jet mode turns off
    """

    OFF = "@OFF"
    COOL = "@COOL_JET"
    HEAT = "@HEAT_JET"
    DRY = "@DRY_JET_W"
    HIMALAYAS = "@HIMALAYAS_COOL"


class ACVSwingMode(enum.Enum):
    """The vertical swing mode for an AC/HVAC device.

    Blades are numbered vertically from 1 (topmost)
    to 6.

    All is 100.
    """

    OFF = "@OFF"
    ONE = "@1"
    TWO = "@2"
    THREE = "@3"
    FOUR = "@4"
    FIVE = "@5"
    SIX = "@6"
    ALL = "@100"


class ACHSwingMode(enum.Enum):
    """The horizontal swing mode for an AC/HVAC device.

    Blades are numbered horizontally from 1 (leftmost)
    to 5.

    Left half goes from 1-3, and right half goes from
    3-5.

    All is 100.
    """

    OFF = "@OFF"
    ONE = "@1"
    TWO = "@2"
    THREE = "@3"
    FOUR = "@4"
    FIVE = "@5"
    LEFT_HALF = "@13"
    RIGHT_HALF = "@35"
    ALL = "@100"


class ACMode(enum.Enum):
    """The operation mode for an AC/HVAC device."""

    COOL = "@AC_MAIN_OPERATION_MODE_COOL_W"
    DRY = "@AC_MAIN_OPERATION_MODE_DRY_W"
    FAN = "@AC_MAIN_OPERATION_MODE_FAN_W"
    AI = "@AC_MAIN_OPERATION_MODE_AI_W"
    HEAT = "@AC_MAIN_OPERATION_MODE_HEAT_W"
    AIRCLEAN = "@AC_MAIN_OPERATION_MODE_AIRCLEAN_W"
    ACO = "@AC_MAIN_OPERATION_MODE_ACO_W"
    AROMA = "@AC_MAIN_OPERATION_MODE_AROMA_W"
    ENERGY_SAVING = "@AC_MAIN_OPERATION_MODE_ENERGY_SAVING_W"
    ENERGY_SAVER = "@AC_MAIN_OPERATION_MODE_ENERGY_SAVER_W"


class ACFanSpeed(enum.Enum):
    """The fan speed for an AC/HVAC device."""

    SLOW = "@AC_MAIN_WIND_STRENGTH_SLOW_W"
    SLOW_LOW = "@AC_MAIN_WIND_STRENGTH_SLOW_LOW_W"
    LOW = "@AC_MAIN_WIND_STRENGTH_LOW_W"
    LOW_MID = "@AC_MAIN_WIND_STRENGTH_LOW_MID_W"
    MID = "@AC_MAIN_WIND_STRENGTH_MID_W"
    MID_HIGH = "@AC_MAIN_WIND_STRENGTH_MID_HIGH_W"
    HIGH = "@AC_MAIN_WIND_STRENGTH_HIGH_W"
    POWER = "@AC_MAIN_WIND_STRENGTH_POWER_W"
    AUTO = "@AC_MAIN_WIND_STRENGTH_AUTO_W"
    NATURE = "@AC_MAIN_WIND_STRENGTH_NATURE_W"
    R_LOW = "@AC_MAIN_WIND_STRENGTH_LOW_RIGHT_W"
    R_MID = "@AC_MAIN_WIND_STRENGTH_MID_RIGHT_W"
    R_HIGH = "@AC_MAIN_WIND_STRENGTH_HIGH_RIGHT_W"
    L_LOW = "@AC_MAIN_WIND_STRENGTH_LOW_LEFT_W"
    L_MID = "@AC_MAIN_WIND_STRENGTH_MID_LEFT_W"
    L_HIGH = "@AC_MAIN_WIND_STRENGTH_HIGH_LEFT_W"
    L_LOWR_LOW = (
        "@AC_MAIN_WIND_STRENGTH_LOW_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_LOW_RIGHT_W"
    )
    L_LOWR_MID = (
        "@AC_MAIN_WIND_STRENGTH_LOW_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_MID_RIGHT_W"
    )
    L_LOWR_HIGH = (
        "@AC_MAIN_WIND_STRENGTH_LOW_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_HIGH_RIGHT_W"
    )
    L_MIDR_LOW = (
        "@AC_MAIN_WIND_STRENGTH_MID_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_LOW_RIGHT_W"
    )
    L_MIDR_MID = (
        "@AC_MAIN_WIND_STRENGTH_MID_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_MID_RIGHT_W"
    )
    L_MIDR_HIGH = (
        "@AC_MAIN_WIND_STRENGTH_MID_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_HIGH_RIGHT_W"
    )
    L_HIGHR_LOW = (
        "@AC_MAIN_WIND_STRENGTH_HIGH_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_LOW_RIGHT_W"
    )
    L_HIGHR_MID = (
        "@AC_MAIN_WIND_STRENGTH_HIGH_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_MID_RIGHT_W"
    )
    L_HIGHR_HIGH = (
        "@AC_MAIN_WIND_STRENGTH_HIGH_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_HIGH_RIGHT_W"
    )
    AUTO_2 = (
        "@AC_MAIN_WIND_STRENGTH_AUTO_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_AUTO_RIGHT_W"
    )
    POWER_2 = (
        "@AC_MAIN_WIND_STRENGTH_POWER_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_POWER_RIGHT_W"
    )
    LONGPOWER = (
        "@AC_MAIN_WIND_STRENGTH_LONGPOWER_LEFT_W|"
        "AC_MAIN_WIND_STRENGTH_LONGPOWER_RIGHT_W"
    )


class ACOp(enum.Enum):
    """Whether a device is on or off."""

    OFF = "@AC_MAIN_OPERATION_OFF_W"
    RIGHT_ON = "@AC_MAIN_OPERATION_RIGHT_ON_W"  # Right fan only.
    LEFT_ON = "@AC_MAIN_OPERATION_LEFT_ON_W"  # Left fan only.
    ALL_ON = "@AC_MAIN_OPERATION_ALL_ON_W"  # Both fans (or only fan) on.


class ACDevice(Device):
    """Higher-level operations on an AC/HVAC device, such as a heat
    pump.
    """

    @property
    def f2c(self):
        """Get a dictionary mapping Fahrenheit to Celsius temperatures for
        this device.

        Unbelievably, SmartThinQ devices have their own lookup tables
        for mapping the two temperature scales. You can get *close* by
        using a real conversion between the two temperature scales, but
        precise control requires using the custom LUT.
        """
        pass

    @property
    def c2f(self):
        """Get an inverse mapping from Celsius to Fahrenheit.

        Just as unbelievably, this is not exactly the inverse of the
        `f2c` map. There are a few values in this reverse mapping that
        are not in the other.
        """
        pass

    @property
    def supported_operations(self):
        """Get a list of the ACOp Operations the device supports."""
        pass

    @property
    def supported_on_operation(self):
        """Get the most correct "On" operation the device supports.
        :raises ValueError: If ALL_ON is not supported, but there are
            multiple supported ON operations. If a model raises this,
            its behaviour needs to be determined so this function can
            make a better decision.
        """
        pass

    def set_celsius(self, c):
        """Set the device's target temperature in Celsius degrees."""
        pass

    def set_fahrenheit(self, f):
        """Set the device's target temperature in Fahrenheit degrees."""
        pass

    def set_zones(self, zones):
        """Turn off or on the device's zones.

        The `zones` parameter is a list of dicts with these keys:
        - "No": The zone index. A string containing a number,
          starting from 1.
        - "Cfg": Whether the zone is enabled. A string, either "1" or
          "0".
        - "State": Whether the zone is open. Also "1" or "0".
        """
        pass

    def get_zones(self):
        """Get the status of the zones, including whether a zone is
        configured.

        The result is a list of dicts with the same format as described in
        `set_zones`.
        """
        pass

    def set_jet_mode(self, jet_opt):
        """Set jet mode to a value from the `ACJetMode` enum."""
        pass

    def set_fan_speed(self, speed):
        """Set the fan speed to a value from the `ACFanSpeed` enum."""
        pass

    def set_horz_swing(self, swing):
        """Set the horizontal swing to a value from the `ACHSwingMode` enum."""
        pass

    def set_vert_swing(self, swing):
        """Set the vertical swing to a value from the `ACVSwingMode` enum."""
        pass

    def set_mode(self, mode):
        """Set the device's operating mode to an `OpMode` value."""
        pass

    def set_on(self, is_on):
        """Turn on or off the device (according to a boolean)."""
        pass

    def get_filter_state(self):
        """Get information about the filter."""
        pass

    def get_mfilter_state(self):
        """Get information about the "MFilter" (not sure what this is)."""
        pass

    def get_energy_target(self):
        """Get the configured energy target data."""
        pass

    def get_outdoor_power(self):
        """Get instant power usage in watts of the outdoor unit"""
        pass

    def get_power(self):
        """Get the instant power usage in watts of the whole unit"""
        pass

    def get_light(self):
        """Get a Boolean indicating whether the display light is on."""
        pass

    def get_volume(self):
        """Get the speaker volume level."""
        pass

    def poll(self):
        """Poll the device's current state.

        Monitoring must be started first with `monitor_start`. Return
        either an `ACStatus` object or `None` if the status is not yet
        available.
        """
        pass


class ACStatus(object):
    """Higher-level information about an AC device's current status."""

    def __init__(self, ac, data):
        raise NotImplementedError

    @staticmethod
    def _str_to_num(s):
        """Convert a string to either an `int` or a `float`.

        Troublingly, the API likes values like "18", without a trailing
        ".0", for whole numbers. So we use `int`s for integers and
        `float`s for non-whole numbers.
        """
        pass

    @property
    def temp_cur_c(self):
        pass

    @property
    def temp_cur_f(self):
        pass

    @property
    def temp_cfg_c(self):
        pass

    @property
    def temp_cfg_f(self):
        pass

    @property
    def mode(self):
        pass

    @property
    def fan_speed(self):
        pass

    @property
    def horz_swing(self):
        pass

    @property
    def vert_swing(self):
        pass

    @property
    def is_on(self):
        pass

    def __str__(self):
        raise NotImplementedError
