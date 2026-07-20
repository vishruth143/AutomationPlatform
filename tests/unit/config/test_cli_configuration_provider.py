from uap.config.providers.cli_configuration_provider import (
    CliConfigurationProvider,
)


def test_get_cli_argument() -> None:
    provider = CliConfigurationProvider(
        {
            "browser": "edge",
            "headless": False,
        }
    )

    assert provider.get("browser") == "edge"


def test_has_cli_argument() -> None:
    provider = CliConfigurationProvider(
        {
            "timeout": 120,
        }
    )

    assert provider.has("timeout")


def test_missing_cli_argument_returns_default() -> None:
    provider = CliConfigurationProvider({})

    assert provider.get("retries", 3) == 3


def test_cli_provider_priority() -> None:
    provider = CliConfigurationProvider({})

    assert provider.priority == 30
