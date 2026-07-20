from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus


def test_descriptor_holds_identity_and_layer() -> None:
    descriptor = PluginDescriptor(
        identity="ui.playwright",
        layer="ui",
        contract_conformance=ContractConformance.CONFORMANT,
        readiness_status=ReadinessStatus.LOADED,
    )

    assert descriptor.identity == "ui.playwright"
    assert descriptor.layer == "ui"


def test_descriptor_can_record_a_failure_reason() -> None:
    descriptor = PluginDescriptor(
        identity="ui.broken",
        layer="ui",
        contract_conformance=ContractConformance.NON_CONFORMANT,
        readiness_status=ReadinessStatus.FAILED,
        failure_reason="missing required method 'execute'",
    )

    assert descriptor.readiness_status == ReadinessStatus.FAILED
    assert descriptor.failure_reason == "missing required method 'execute'"


def test_descriptor_is_immutable() -> None:
    descriptor = PluginDescriptor(
        identity="ui.playwright",
        layer="ui",
        contract_conformance=ContractConformance.CONFORMANT,
        readiness_status=ReadinessStatus.LOADED,
    )

    try:
        descriptor.identity = "changed"  # type: ignore[misc]
        raise AssertionError("expected descriptor mutation to fail")
    except AttributeError:
        pass
