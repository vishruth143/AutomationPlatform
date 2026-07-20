from dataclasses import dataclass
from enum import Enum


class ContractConformance(Enum):
    """Whether a discovered plugin/adapter satisfies the required plugin
    contract (FR-028)."""

    CONFORMANT = "conformant"
    NON_CONFORMANT = "non_conformant"


class ReadinessStatus(Enum):
    """Whether a discovered plugin/adapter loaded successfully (FR-009)."""

    LOADED = "loaded"
    FAILED = "failed"


@dataclass(frozen=True)
class PluginDescriptor:
    """Metadata describing a discoverable plugin/adapter, produced once at
    startup by Plugin Discovery (FR-042).

    Identity and contract-conformance are immutable for the process lifetime.
    Activation state is intentionally NOT a field here — it is owned and
    transitioned separately by the Adapter Manager, never by Plugin Discovery.
    """

    identity: str
    layer: str
    contract_conformance: ContractConformance
    readiness_status: ReadinessStatus
    failure_reason: str | None = None
