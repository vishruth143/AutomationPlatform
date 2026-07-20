from enum import IntEnum


class ConfigurationSource(IntEnum):
    """Configuration source precedence."""

    DEFAULT = 0
    FILE = 10
    ENVIRONMENT = 20
    COMMAND_LINE = 30
