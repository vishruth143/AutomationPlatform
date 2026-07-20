import sys

from _module_scan import SRC_ROOT, top_level_external_imports

# The only non-stdlib, non-`uap` package the Framework Core may import
# (pyproject.toml's sole runtime dependency). Any other external package
# found here would necessarily be a concrete automation-tool package, since
# no adapters are implemented as part of the Framework Core itself.
ALLOWED_THIRD_PARTY = {"yaml"}


def test_no_module_imports_an_adapter_package_directly() -> None:
    violations = []

    for py_file in SRC_ROOT.rglob("*.py"):
        for module in top_level_external_imports(py_file):
            if (
                module == "uap"
                or module in ALLOWED_THIRD_PARTY
                or module in sys.stdlib_module_names
            ):
                continue
            relative_path = py_file.relative_to(SRC_ROOT)
            violations.append(f"{relative_path} imports non-framework package '{module}'")

    assert not violations, "\n".join(violations)
