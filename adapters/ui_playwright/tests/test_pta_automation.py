"""All tests for the pta_automation application (practicetestautomation.com).

Keep every scenario for this application in this one file, regardless of
which feature/page it exercises (login, exceptions, table, ...) — group by
application, not by feature.
"""

from uap.config.configuration_manager import ConfigurationManager

from apps.pta_automation.login_adapter import PlaywrightLoginAdapter


def _login_adapter(config: ConfigurationManager, browser_name: str) -> PlaywrightLoginAdapter:
    return PlaywrightLoginAdapter(
        base_url=config.get("ui.base_url"),
        headless=config.get("ui.headless", True),
        browser_name=browser_name,
    )


# --- Test Login Page (/practice-test-login/) ---


def test_positive_login_succeeds(config: ConfigurationManager, browser_name: str) -> None:
    _login_adapter(config, browser_name).run_positive_login()


def test_invalid_username_shows_error(config: ConfigurationManager, browser_name: str) -> None:
    _login_adapter(config, browser_name).run_invalid_username()


def test_invalid_password_shows_error(config: ConfigurationManager, browser_name: str) -> None:
    _login_adapter(config, browser_name).run_invalid_password()
