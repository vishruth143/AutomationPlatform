from uap.plugins.plugin_contract import Plugin
from uap.plugins.plugin_descriptor import ContractConformance
from uap.plugins.plugin_validation import validate_conformance


class _ConformingPlugin(Plugin):
    @property
    def identity(self) -> str:
        return "svc.a"

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return ["clock"]


class _EmptyIdentityPlugin(Plugin):
    @property
    def identity(self) -> str:
        return ""

    @property
    def layer(self) -> str:
        return "ui"

    @property
    def dependencies(self) -> list[str]:
        return []


def test_conforming_plugin_passes_validation() -> None:
    conformance, reason = validate_conformance(_ConformingPlugin())

    assert conformance == ContractConformance.CONFORMANT
    assert reason is None


def test_object_that_does_not_implement_plugin_fails_validation() -> None:
    conformance, reason = validate_conformance(object())

    assert conformance == ContractConformance.NON_CONFORMANT
    assert reason is not None


def test_empty_identity_fails_validation() -> None:
    conformance, reason = validate_conformance(_EmptyIdentityPlugin())

    assert conformance == ContractConformance.NON_CONFORMANT
    assert reason is not None
