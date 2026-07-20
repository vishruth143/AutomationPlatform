from uap.adapter_manager.adapter_manager_exception import (
    AdapterNotReadyError,
    DuplicateAdapterRegistrationError,
    UnknownAdapterError,
)
from uap.adapter_manager.adapter_status import AdapterStatus
from uap.contracts.adapter_manager import AdapterManager as AdapterManagerPort
from uap.plugins.plugin_descriptor import PluginDescriptor, ReadinessStatus


class DefaultAdapterManager(AdapterManagerPort):
    """Manages discovered adapters' runtime lifecycle: activation/deactivation,
    readiness validation, and status reporting.

    Depends only on the read-only `PluginDescriptor` shape produced by Plugin
    Discovery and on `common` — never on `di`, `registry`, `events`,
    `execution`, or `orchestrator` (per plan.md's module boundaries).
    """

    def __init__(self) -> None:
        self._descriptors: dict[str, PluginDescriptor] = {}
        self._active: dict[str, bool] = {}

    def register(self, descriptor: PluginDescriptor) -> None:
        """Begin managing `descriptor`.

        Raises `DuplicateAdapterRegistrationError` if its identity is already managed.
        """
        if descriptor.identity in self._descriptors:
            raise DuplicateAdapterRegistrationError(descriptor.identity)

        self._descriptors[descriptor.identity] = descriptor
        self._active[descriptor.identity] = False

    def activate(self, identity: str) -> None:
        """Activate a managed adapter.

        Raises `UnknownAdapterError` if `identity` is not managed, or
        `AdapterNotReadyError` if the adapter failed to load.
        """
        descriptor = self._require(identity)

        if descriptor.readiness_status is not ReadinessStatus.LOADED:
            raise AdapterNotReadyError(identity, descriptor.failure_reason)

        self._active[identity] = True

    def deactivate(self, identity: str) -> None:
        """Deactivate a managed adapter. Raises `UnknownAdapterError` if unmanaged."""
        self._require(identity)
        self._active[identity] = False

    def is_active(self, identity: str) -> bool:
        self._require(identity)
        return self._active[identity]

    def status(self, identity: str) -> AdapterStatus:
        descriptor = self._require(identity)
        return AdapterStatus(descriptor=descriptor, active=self._active[identity])

    def statuses(self) -> list[AdapterStatus]:
        return [self.status(identity) for identity in sorted(self._descriptors)]

    def _require(self, identity: str) -> PluginDescriptor:
        if identity not in self._descriptors:
            raise UnknownAdapterError(identity)
        return self._descriptors[identity]
