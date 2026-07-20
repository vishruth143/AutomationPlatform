from uap.config.configuration_manager import ConfigurationManager
from uap.config.configuration_provider import ConfigurationProvider


class ConfigurationBuilder:
    """Builds a ConfigurationManager from configuration providers."""

    def __init__(self) -> None:
        self._manager = ConfigurationManager()

    def add_provider(
        self,
        provider: ConfigurationProvider,
    ) -> "ConfigurationBuilder":
        self._manager.add_provider(provider)
        return self

    def build(self) -> ConfigurationManager:
        return self._manager
