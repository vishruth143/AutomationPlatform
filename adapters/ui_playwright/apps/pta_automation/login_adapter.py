"""Playwright-based UI adapter for practicetestautomation.com's Test Login Page.

Implements the Framework Core's `AdapterPlugin` contract
(`uap.plugins.adapter_contract.AdapterPlugin`) so it can be discovered via
`PluginDiscovery` and driven by the `ExecutionOrchestrator`, without the Core
ever importing Playwright itself.

Scenario/assertion logic lives here; element locators and low-level page
interactions live in `apps.pta_automation.pages` (Page Object Model).

Covers the site's three documented login test cases
(https://practicetestautomation.com/practice-test-login/):
1. Positive login with valid credentials.
2. Negative login with an invalid username.
3. Negative login with an invalid password.
"""

from __future__ import annotations

import logging as _stdlib_logging
from typing import TYPE_CHECKING

from playwright.sync_api import expect, sync_playwright
from uap.logging.log_record import LogRecord
from uap.logging.logger import DefaultLogger
from uap.plugins.adapter_contract import AdapterPlugin

from apps.pta_automation.pages.logged_in_page import LoggedInPage
from apps.pta_automation.pages.login_page import LoginPage

if TYPE_CHECKING:
    from uap.execution.execution_sub_scope import ExecutionSubScope

VALID_USERNAME = "student"
VALID_PASSWORD = "Password123"


def _stdlib_sink(record: LogRecord) -> None:
    """Forward Core log records into Python's stdlib `logging`, so pytest's
    `log_file` option (configured in pyproject.toml) captures them to a file."""
    fields = " ".join(f"{key}={value}" for key, value in record.fields.items())
    message = f"{record.message} [{fields}]" if fields else record.message
    _stdlib_logging.getLogger(record.logger_name).log(record.level.value, message)


class PlaywrightLoginAdapter(AdapterPlugin):
    """Drives the Test Login Page's three documented scenarios via Playwright."""

    def __init__(
        self,
        base_url: str,
        headless: bool = True,
        browser_name: str = "chromium",
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._headless = headless
        self._browser_name = browser_name
        self._logger = DefaultLogger("uap.ui_playwright.pta_automation.login", sink=_stdlib_sink)

    @property
    def identity(self) -> str:
        return "ui.playwright.pta_automation.login"

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return ["configuration"]

    @property
    def contract_version(self) -> str:
        return "1.0"

    def run_positive_login(self, scope: ExecutionSubScope | None = None) -> None:
        """Test case 1: valid username + valid password logs in successfully."""
        self._logger.info(
            "starting positive login scenario",
            base_url=self._base_url,
            browser=self._browser_name,
        )
        with sync_playwright() as playwright:
            browser = getattr(playwright, self._browser_name).launch(headless=self._headless)
            page = browser.new_page()
            try:
                login_page = LoginPage(page, self._base_url).open()
                login_page.login(VALID_USERNAME, VALID_PASSWORD)

                logged_in_page = LoggedInPage(page, self._base_url)
                expect(page).to_have_url(logged_in_page.url)
                expect(logged_in_page.heading).to_contain_text("Logged In Successfully")
                expect(logged_in_page.logout_link).to_be_visible()

                self._logger.info("positive login scenario passed")
                if scope is not None:
                    scope.set("result", "positive_login_passed")
            except Exception:
                self._logger.error("positive login scenario failed")
                raise
            finally:
                browser.close()

    def run_invalid_username(self, scope: ExecutionSubScope | None = None) -> None:
        """Test case 2: an unrecognized username shows the expected error."""
        self._logger.info(
            "starting invalid username scenario",
            base_url=self._base_url,
            browser=self._browser_name,
        )
        with sync_playwright() as playwright:
            browser = getattr(playwright, self._browser_name).launch(headless=self._headless)
            page = browser.new_page()
            try:
                login_page = LoginPage(page, self._base_url).open()
                login_page.login("incorrectUser", VALID_PASSWORD)

                expect(login_page.error_message).to_be_visible()
                expect(login_page.error_message).to_have_text("Your username is invalid!")

                self._logger.info("invalid username scenario passed")
                if scope is not None:
                    scope.set("result", "invalid_username_error_shown")
            except Exception:
                self._logger.error("invalid username scenario failed")
                raise
            finally:
                browser.close()

    def run_invalid_password(self, scope: ExecutionSubScope | None = None) -> None:
        """Test case 3: an incorrect password shows the expected error."""
        self._logger.info(
            "starting invalid password scenario",
            base_url=self._base_url,
            browser=self._browser_name,
        )
        with sync_playwright() as playwright:
            browser = getattr(playwright, self._browser_name).launch(headless=self._headless)
            page = browser.new_page()
            try:
                login_page = LoginPage(page, self._base_url).open()
                login_page.login(VALID_USERNAME, "incorrectPassword")

                expect(login_page.error_message).to_be_visible()
                expect(login_page.error_message).to_have_text("Your password is invalid!")

                self._logger.info("invalid password scenario passed")
                if scope is not None:
                    scope.set("result", "invalid_password_error_shown")
            except Exception:
                self._logger.error("invalid password scenario failed")
                raise
            finally:
                browser.close()
