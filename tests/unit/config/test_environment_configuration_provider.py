import os

from uap.config.providers.environment_configuration_provider import (
    EnvironmentConfigurationProvider,
)


def test_get_environment_variable() -> None:
    os.environ["UAP_BROWSER"] = "firefox"

    provider = EnvironmentConfigurationProvider()

    assert provider.get("UAP_BROWSER") == "firefox"


def test_has_environment_variable() -> None:
    os.environ["UAP_TIMEOUT"] = "60"

    provider = EnvironmentConfigurationProvider()

    assert provider.has("UAP_TIMEOUT")


def test_missing_environment_variable_returns_default() -> None:
    provider = EnvironmentConfigurationProvider()

    assert provider.get("UNKNOWN_KEY", "default") == "default"


def test_environment_provider_priority() -> None:
    provider = EnvironmentConfigurationProvider()

    assert provider.priority == 20
