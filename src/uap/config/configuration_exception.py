class ConfigurationError(Exception):
    """Base exception for configuration-related errors."""


class MissingConfigurationError(ConfigurationError):
    """Raised when one or more required configuration values are missing.

    Reports all missing keys at once so callers can fail fast with a
    complete, actionable error before automation execution begins.
    """

    def __init__(self, missing_keys: list[str]) -> None:
        self.missing_keys = missing_keys
        joined = ", ".join(missing_keys)
        super().__init__(f"Missing required configuration value(s): {joined}")
