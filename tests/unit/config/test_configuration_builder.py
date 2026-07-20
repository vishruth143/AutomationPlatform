from uap.config.configuration_builder import ConfigurationBuilder
from uap.config.providers.dictionary_configuration_provider import (
    DictionaryConfigurationProvider,
)


def test_builder_creates_configuration_manager() -> None:
    manager = (
        ConfigurationBuilder()
        .add_provider(
            DictionaryConfigurationProvider(
                {"browser": "chromium"},
            )
        )
        .build()
    )

    assert manager.get("browser") == "chromium"
