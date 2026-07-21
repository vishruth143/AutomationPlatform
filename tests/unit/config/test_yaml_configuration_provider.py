from pathlib import Path

from uap.config.providers.yaml_configuration_provider import (
    YamlConfigurationProvider,
)


def test_load_yaml_configuration() -> None:
    provider = YamlConfigurationProvider(Path("tests/resources/config.yaml"))

    provider.load()

    assert provider.get("browser") == "chromium"
    assert provider.get("timeout") == 30
    assert provider.get("headless") is True


def test_get_nested_value() -> None:
    provider = YamlConfigurationProvider("tests/resources/config.yaml")

    provider.load()

    assert provider.get("application.name") == "UAP"


def test_has_supports_nested_keys() -> None:
    provider = YamlConfigurationProvider("tests/resources/config.yaml")

    provider.load()

    assert provider.has("application.name") is True
    assert provider.has("application.missing") is False
    assert provider.has("missing_top_level.name") is False
