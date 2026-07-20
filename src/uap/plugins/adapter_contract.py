from abc import abstractmethod

from uap.plugins.plugin_contract import Plugin


class AdapterPlugin(Plugin):
    """The contract an adapter (a plugin bound to one automation layer) must
    implement, extending `Plugin` with adapter-specific metadata (FR-027, FR-028).

    Adds a `contract_version`, since plan.md treats adapter contract changes
    as a breaking-change class requiring an explicit version bump — callers
    can use this to detect an incompatible adapter before activating it.
    """

    @property
    @abstractmethod
    def contract_version(self) -> str:
        """The version of the adapter contract this adapter was built against."""
        ...
