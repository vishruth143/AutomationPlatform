from typing import Any

from uap.config.configuration_manager import ConfigurationManager
from uap.config.configuration_provider import ConfigurationProvider
from uap.config.providers.cli_configuration_provider import (
    CliConfigurationProvider,
)
from uap.config.providers.dictionary_configuration_provider import (
    DictionaryConfigurationProvider,
)


class FakeProvider(ConfigurationProvider):
    @property
    def priority(self) -> int:
        return 100

    def load(self) -> None:
        pass

    def get(self, key: str, default: Any = None) -> Any:
        data = {
            "username": "admin",
            "password": "secret",
        }
        return data.get(key, default)

    def has(self, key: str) -> bool:
        return key in {"username", "password"}

    def keys(self) -> list[str]:
        return ["username", "password"]


class HighPriorityProvider(ConfigurationProvider):
    @property
    def priority(self) -> int:
        return 200

    def load(self) -> None:
        pass

    def get(self, key: str, default: Any = None) -> Any:
        data = {
            "username": "superadmin",
        }
        return data.get(key, default)

    def has(self, key: str) -> bool:
        return key == "username"

    def keys(self) -> list[str]:
        return ["username"]


class LoadTrackingProvider(ConfigurationProvider):
    def __init__(self) -> None:
        self.loaded = False

    @property
    def priority(self) -> int:
        return 0

    def load(self) -> None:
        self.loaded = True

    def get(self, key: str, default: Any = None):
        return default

    def has(self, key: str) -> bool:
        return False

    def keys(self) -> list[str]:
        return []


def test_add_provider() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())

    assert manager.has("username")


def test_configuration_manager_is_created() -> None:
    """ConfigurationManager should be instantiated."""
    manager = ConfigurationManager()

    assert manager is not None


def test_get_existing_value() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())

    assert manager.get("username") == "admin"


def test_highest_priority_provider_wins() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())
    manager.add_provider(HighPriorityProvider())

    assert manager.get("username") == "superadmin"


def test_cli_provider_overrides_dictionary_provider() -> None:
    manager = ConfigurationManager()

    manager.add_provider(
        DictionaryConfigurationProvider(
            {
                "browser": "chromium",
                "timeout": 30,
            },
            priority=10,
        )
    )

    manager.add_provider(
        CliConfigurationProvider(
            {
                "browser": "firefox",
            },
            priority=30,
        )
    )

    assert manager.get("browser") == "firefox"
    assert manager.get("timeout") == 30


def test_provider_is_loaded_when_registered() -> None:
    provider = LoadTrackingProvider()

    manager = ConfigurationManager()
    manager.add_provider(provider)

    assert provider.loaded is True


def test_override_takes_precedence_over_providers() -> None:
    manager = ConfigurationManager()

    manager.add_provider(HighPriorityProvider())
    manager.set("username", "overridden")

    assert manager.get("username") == "overridden"


def test_remove_clears_a_single_override() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())
    manager.set("username", "overridden")
    manager.remove("username")

    assert manager.get("username") == "admin"


def test_clear_removes_all_overrides() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())
    manager.set("username", "overridden")
    manager.set("extra", "value")
    manager.clear()

    assert manager.get("username") == "admin"
    assert manager.has("extra") is False


def test_keys_returns_union_of_overrides_and_providers() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())
    manager.set("extra", "value")

    assert manager.keys() == ["extra", "password", "username"]


def test_validate_required_passes_when_all_keys_present() -> None:
    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())

    manager.validate_required(["username", "password"])


def test_validate_required_raises_with_all_missing_keys() -> None:
    from uap.config.configuration_exception import MissingConfigurationError

    manager = ConfigurationManager()

    manager.add_provider(FakeProvider())

    try:
        manager.validate_required(["username", "api_key", "base_url"])
        raise AssertionError("expected MissingConfigurationError")
    except MissingConfigurationError as error:
        assert error.missing_keys == ["api_key", "base_url"]
