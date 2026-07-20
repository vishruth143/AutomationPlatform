import importlib

from uap.plugins.plugin_contract import Plugin
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus
from uap.plugins.plugin_validation import validate_conformance


class PluginDiscovery:
    """Finds and validates plugins/adapters once at startup (FR-007, FR-042).

    Each target is a `'module:ClassName'` string (entry-point style). A
    failure to import the module, find the class, instantiate it, or
    conform to the `Plugin` contract is captured as a failed
    `PluginDescriptor` rather than raised, so it never blocks discovery of
    the remaining targets (FR-009).
    """

    def discover(self, targets: list[str]) -> list[PluginDescriptor]:
        return [self._discover_one(target) for target in targets]

    def _discover_one(self, target: str) -> PluginDescriptor:
        try:
            plugin = self._load(target)
        except Exception as error:  # noqa: BLE001 - isolate a failing plugin (FR-009)
            return PluginDescriptor(
                identity=target,
                layer="unknown",
                contract_conformance=ContractConformance.NON_CONFORMANT,
                readiness_status=ReadinessStatus.FAILED,
                failure_reason=str(error),
            )

        conformance, failure_reason = validate_conformance(plugin)
        if conformance is ContractConformance.NON_CONFORMANT:
            return PluginDescriptor(
                identity=target,
                layer="unknown",
                contract_conformance=conformance,
                readiness_status=ReadinessStatus.FAILED,
                failure_reason=failure_reason,
            )

        return PluginDescriptor(
            identity=plugin.identity,
            layer=plugin.layer,
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )

    @staticmethod
    def _load(target: str) -> Plugin:
        module_name, separator, class_name = target.partition(":")
        if not separator or not module_name or not class_name:
            raise ValueError(f"invalid discovery target '{target}', expected 'module:ClassName'")

        module = importlib.import_module(module_name)
        plugin_class = getattr(module, class_name)
        return plugin_class()  # type: ignore[no-any-return]
