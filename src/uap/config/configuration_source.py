from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ConfigurationSource:
    """Represents a configuration source."""

    name: str
    priority: int
    enabled: bool = True