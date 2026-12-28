"""UX-061, QA-010 point 3: no inline script and no inline handler in any template. The policy of the
box allows no inline style either, so no template carries a style attribute."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

TEMPLATES = Path(__file__).resolve().parents[2] / "src" / "qapro" / "web" / "templates"
FILES = sorted(TEMPLATES.rglob("*.html"))


def test_there_are_templates() -> None:
    assert len(FILES) >= 8


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_no_inline_script(path: Path) -> None:
    text = path.read_text()
    for tag in re.findall(r"<script\b[^>]*>", text, re.IGNORECASE):
        assert "src=" in tag, f"{path.name}: {tag}"
    assert not re.search(r"<script\b[^>]*>\s*[^<\s]", text, re.IGNORECASE), path.name


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_no_inline_handler_or_style(path: Path) -> None:
    text = path.read_text()
    assert not re.search(r"\son[a-z]+\s*=", text, re.IGNORECASE), path.name
    assert not re.search(r"\sstyle\s*=", text, re.IGNORECASE), path.name
    assert "javascript:" not in text.lower(), path.name


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_nothing_loads_from_another_site(path: Path) -> None:
    assert not re.search(r"(src|href)\s*=\s*\"(https?:)?//", path.read_text()), path.name
