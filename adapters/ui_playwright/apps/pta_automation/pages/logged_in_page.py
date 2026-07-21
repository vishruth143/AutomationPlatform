"""Page Object for the post-login success page (/logged-in-successfully/)."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class LoggedInPage:
    """Encapsulates locators for the page shown after a successful login."""

    _PATH = "/logged-in-successfully/"

    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")

    @property
    def url(self) -> str:
        return f"{self._base_url}{self._PATH}"

    @property
    def heading(self) -> Locator:
        return self._page.locator("h1")

    @property
    def logout_link(self) -> Locator:
        return self._page.get_by_role("link", name="Log out")
