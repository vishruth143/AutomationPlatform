from uap.plugins.plugin_contract import Plugin
from uap.plugins.plugin_descriptor import ContractConformance


def validate_conformance(candidate: object) -> tuple[ContractConformance, str | None]:
    """Validate that `candidate` satisfies the `Plugin` contract (FR-028).

    Returns a `(conformance, failure_reason)` pair; `failure_reason` is
    `None` when `conformance` is `CONFORMANT`. Never raises — any error
    encountered while inspecting `candidate` is captured as a failure reason
    instead, so one misbehaving plugin cannot halt discovery of the rest
    (FR-009).
    """
    if not isinstance(candidate, Plugin):
        return (
            ContractConformance.NON_CONFORMANT,
            f"{type(candidate).__name__} does not implement the Plugin contract",
        )

    try:
        identity = candidate.identity
        layer = candidate.layer
        _ = candidate.dependencies
    except Exception as error:  # noqa: BLE001 - isolate a misbehaving plugin (FR-009)
        return ContractConformance.NON_CONFORMANT, str(error)

    if not identity or not layer:
        return ContractConformance.NON_CONFORMANT, "identity and layer must both be non-empty"

    return ContractConformance.CONFORMANT, None
