from uap.plugins.plugin_contract import Plugin


class ValidPlugin(Plugin):
    """A minimal, fully-conforming plugin used to exercise successful discovery."""

    @property
    def identity(self) -> str:
        return "ui.valid"

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return []


class NotAPlugin:
    """Does not implement the `Plugin` contract at all."""


class BrokenPlugin(Plugin):
    """Implements `Plugin` but raises while being inspected."""

    @property
    def identity(self) -> str:
        raise RuntimeError("boom")

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return []
