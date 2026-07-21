import os
from pathlib import Path

import pytest
from uap.config.configuration_manager import ConfigurationManager
from uap.config.providers.yaml_configuration_provider import YamlConfigurationProvider

REPO_ROOT = Path(__file__).resolve().parents[3]

_ALL_BROWSERS = ["chromium", "firefox", "webkit"]


def _requested_browsers() -> list[str]:
    """Which Playwright engines to run tests against.

    Defaults to all three; override with a comma-separated `UAP_BROWSERS`
    env var, e.g. `UAP_BROWSERS=chromium,firefox`.
    """
    raw = os.environ.get("UAP_BROWSERS")
    if not raw:
        return _ALL_BROWSERS
    requested = [name.strip() for name in raw.split(",") if name.strip()]
    return requested or _ALL_BROWSERS


@pytest.fixture
def config() -> ConfigurationManager:
    environment = os.environ.get("UAP_ENV", "qa")
    manager = ConfigurationManager()
    manager.add_provider(
        YamlConfigurationProvider(REPO_ROOT / "config" / "environments" / f"{environment}.yaml")
    )
    manager.validate_required(["ui.base_url"])
    return manager


@pytest.fixture(params=_requested_browsers())
def browser_name(request: pytest.FixtureRequest) -> str:
    return request.param
