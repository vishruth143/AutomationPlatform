"""Shared helpers for architecture tests: walking `src/uap` and extracting
the modules/packages each file imports, without executing any of the code.
"""

import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "uap"


def imported_uap_modules(file_path: Path) -> set[str]:
    """Return the top-level `uap.<module>` package names imported by `file_path`."""
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    modules: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("uap."):
            modules.add(node.module.split(".")[1])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("uap."):
                    modules.add(alias.name.split(".")[1])

    return modules


def top_level_external_imports(file_path: Path) -> set[str]:
    """Return the top-level package names imported by `file_path`, excluding
    relative imports (which can only reference code within the same package).
    """
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    modules: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            if node.module:
                modules.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name.split(".")[0])

    return modules
