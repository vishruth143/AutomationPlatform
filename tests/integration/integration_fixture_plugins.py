from uap.plugins.plugin_contract import Plugin


class ValidUiPlugin(Plugin):
    """A minimal, fully-conforming plugin used to exercise successful discovery."""

    @property
    def identity(self) -> str:
        return "ui.sample"

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return []


class NotAPlugin:
    """Does not implement the `Plugin` contract at all."""
