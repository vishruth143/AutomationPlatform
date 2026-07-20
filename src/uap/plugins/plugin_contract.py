from abc import ABC, abstractmethod


class Plugin(ABC):
    """The base contract a discoverable plugin must implement (FR-028).

    Declares only what Plugin Discovery needs to identify a plugin and place
    it correctly: its identity, the automation layer/capability it serves,
    and the identities of any services it depends on.
    """

    @property
    @abstractmethod
    def identity(self) -> str:
        """A unique identity for this plugin."""
        ...

    @property
    @abstractmethod
    def layer(self) -> str:
        """The automation layer or capability this plugin serves (e.g. 'ui', 'api')."""
        ...

    @property
    @abstractmethod
    def dependencies(self) -> list[str]:
        """The identities of services this plugin depends on being registered."""
        ...
