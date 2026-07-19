from typing import Any

from uap.config.configuration_manager import ConfigurationManager
from uap.config.configuration_provider import ConfigurationProvider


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
        return key == "username"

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