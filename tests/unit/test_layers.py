"""ARC-010 and ARC-011: the layers, checked on the syntax tree of every module, including imports
inside functions and under a type-checking guard."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "src" / "qapro"

ALLOWED: dict[str, set[str]] = {
    "config": set(),
    "db": {"config"},
    "auth": {"config", "db"},
    "domain": {"config", "db"},
    "execution": {"config", "domain"},
    "web": {"config", "db", "auth", "domain", "execution"},
}

# ARC-011: the only modules that may make an HTTP call. The YouTrack and adapter clients join later.
HTTP_MODULES = {"qapro.auth.oidc"}
HTTP_LIBRARIES = {"httpx", "requests", "urllib.request", "http.client", "aiohttp", "boto3", "botocore"}


def _modules() -> list[tuple[str, ast.Module]]:
    found = []
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT.parent).with_suffix("")
        name = ".".join(rel.parts).removesuffix(".__init__")
        found.append((name, ast.parse(path.read_text(), filename=str(path))))
    return found


def _imports(tree: ast.Module, module: str) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = module.split(".")[: -node.level]
                names.add(".".join([*base, node.module or ""]).rstrip("."))
            elif node.module:
                names.add(node.module)
    return names


def test_every_module_belongs_to_a_layer() -> None:
    for name, _ in _modules():
        parts = name.split(".")
        assert len(parts) == 1 or parts[1] in ALLOWED, f"{name} is outside the layers"


def test_layers_import_only_what_they_may() -> None:
    faults = []
    for name, tree in _modules():
        parts = name.split(".")
        if len(parts) == 1:
            continue
        layer = parts[1]
        for imported in _imports(tree, name):
            if not imported.startswith("qapro."):
                continue
            other = imported.split(".")[1]
            if other != layer and other not in ALLOWED[layer]:
                faults.append(f"{name} imports {imported}")
    assert not faults, faults


def test_only_the_listed_modules_call_http() -> None:
    faults = []
    for name, tree in _modules():
        for imported in _imports(tree, name):
            is_http = imported.split(".")[0] in HTTP_LIBRARIES or imported in HTTP_LIBRARIES
            if is_http and name not in HTTP_MODULES:
                faults.append(f"{name} imports {imported}")
    assert not faults, faults


def test_the_layering_test_sees_a_hidden_import(tmp_path: Path) -> None:
    source = (
        "from typing import TYPE_CHECKING\n"
        "if TYPE_CHECKING:\n    from qapro.web import app\n"
        "def f():\n    import qapro.domain.audit\n"
    )
    tree = ast.parse(source)
    assert _imports(tree, "qapro.db.x") >= {"qapro.web", "qapro.domain.audit"}
