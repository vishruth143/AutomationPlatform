import re

from _module_scan import SRC_ROOT

FORBIDDEN_TOOLS = ["playwright", "selenium", "appium", "locust", "httpx"]


def test_no_references_to_tool_specific_libraries() -> None:
    pattern = re.compile("|".join(FORBIDDEN_TOOLS), re.IGNORECASE)
    violations = []

    for py_file in SRC_ROOT.rglob("*.py"):
        if pattern.search(py_file.read_text(encoding="utf-8")):
            violations.append(str(py_file.relative_to(SRC_ROOT)))

    assert not violations, f"Found tool-specific references in: {violations}"
