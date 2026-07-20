from _module_scan import SRC_ROOT, imported_uap_modules


def test_core_module_is_a_dependency_free_leaf() -> None:
    """`core` is this repo's `common` (plan.md's dependency-free leaf module,
    renamed during scaffolding — see tasks.md's Adapter Manager/Plugin
    Infrastructure notes for the parallel `uap`/`uap_framework_core` and
    logging/execution naming precedents). It must not import any other
    `uap.*` module, so every other module can safely depend on it.
    """
    core_dir = SRC_ROOT / "core"
    violations = []

    for py_file in core_dir.rglob("*.py"):
        imported = imported_uap_modules(py_file)
        if imported:
            violations.append(f"{py_file.relative_to(SRC_ROOT)} imports: {sorted(imported)}")

    assert not violations, "\n".join(violations)
