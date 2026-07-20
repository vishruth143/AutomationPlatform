from dataclasses import dataclass

from uap.plugins.plugin_descriptor import PluginDescriptor


@dataclass(frozen=True)
class AdapterStatus:
    """Point-in-time status of a managed adapter: its immutable descriptor
    combined with the activation state owned by the Adapter Manager."""

    descriptor: PluginDescriptor
    active: bool
