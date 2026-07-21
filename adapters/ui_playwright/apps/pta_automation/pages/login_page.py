"""Page Object for the Test Login Page (/practice-test-login/)."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class LoginPage:
    """Encapsulates locators and low-level actions for the Test Login Page.

    Scenario logic and assertions live in the adapter/tests, not here —
    this class only knows how to interact with the page's elements.
    """

    _PATH = "/practice-test-login/"

    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")

    def open(self) -> LoginPage:
        self._page.goto(f"{self._base_url}{self._PATH}")
        return self

    def login(self, username: str, password: str) -> None:
        self._page.fill("#username", username)
        self._page.fill("#password", password)
        self._page.click("#submit")

    @property
    def error_message(self) -> Locator:
        return self._page.locator("#error")
