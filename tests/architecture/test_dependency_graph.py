from _module_scan import SRC_ROOT, imported_uap_modules

# Encodes plan.md's Module Boundaries table for every module folder that
# currently exists in this repo. `contracts` (the pure ports/abstractions
# layer, outside the table) and `core` (this repo's `common`, the
# dependency-free leaf) are always allowed and are not repeated per entry;
# a module may also always import from itself.
ALWAYS_ALLOWED = {"contracts", "core"}

ALLOWED_DEPENDENCIES: dict[str, set[str]] = {
    "config": set(),  # plan.md's `configuration`: common only
    "logging": set(),  # common only
    "plugins": {"config"},  # `configuration`, common
    "adapter_manager": {"plugins"},  # `plugins` (descriptors, read-only), common
    "di": {"plugins"},  # `plugins` (descriptors only), common
    "events": set(),  # common only
    "execution": {"events", "logging"},  # `events`, `logging`, common
    "orchestrator": {"adapter_manager", "execution", "events"},
    "registry": set(),  # common only
    "health": {"registry", "adapter_manager"},  # `adapter_manager` read-only status
    # `metadata`'s table row lists only `plugins`/`registry`, but its prose
    # Dependencies section explicitly requires Adapter Manager data (see the
    # T038/T040 note in tasks.md) — extended here to match that documented
    # exception, mirroring the same read-only grant `health` already has.
    "metadata": {"plugins", "registry", "adapter_manager"},
}


def test_no_module_depends_on_a_forbidden_module() -> None:
    violations = []

    for module_name, allowed in ALLOWED_DEPENDENCIES.items():
        module_dir = SRC_ROOT / module_name
        if not module_dir.is_dir():
            continue

        permitted = allowed | ALWAYS_ALLOWED | {module_name}

        for py_file in module_dir.rglob("*.py"):
            forbidden = imported_uap_modules(py_file) - permitted
            if forbidden:
                relative_path = py_file.relative_to(SRC_ROOT)
                violations.append(
                    f"{relative_path} imports forbidden module(s): {sorted(forbidden)}"
                )

    assert not violations, "\n".join(violations)
