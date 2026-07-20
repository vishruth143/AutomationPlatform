from uap.config.providers.dictionary_configuration_provider import (
    DictionaryConfigurationProvider,
)


def test_get_existing_key() -> None:
    provider = DictionaryConfigurationProvider(
        {
            "username": "admin",
            "password": "secret",
        }
    )

    assert provider.get("username") == "admin"


def test_missing_key_returns_default() -> None:
    provider = DictionaryConfigurationProvider({})

    assert provider.get("timeout", 30) == 30


def test_has_key() -> None:
    provider = DictionaryConfigurationProvider(
        {
            "browser": "chromium",
        }
    )

    assert provider.has("browser")
    assert not provider.has("headless")


def test_priority() -> None:
    provider = DictionaryConfigurationProvider({}, priority=100)

    assert provider.priority == 100
