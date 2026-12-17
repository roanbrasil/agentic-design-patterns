#!/usr/bin/env python3
"""Assemble MkDocs `site_docs/` directory from repo sources without duplicating files in Git,
and auto-generate the Visual Diagram Gallery (`site_docs/gallery.md`).
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "site_docs"


def main() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True)

    shutil.copy2(ROOT / "README.md", DOCS / "index.md")
    shutil.copy2(ROOT / "COMPARISON.md", DOCS / "COMPARISON.md")
    shutil.copytree(ROOT / "patterns", DOCS / "patterns")
    shutil.copytree(ROOT / "agentic-domain-driven-design", DOCS / "agentic-domain-driven-design")
    shutil.copytree(ROOT / "img", DOCS / "img")
    shutil.copytree(
        ROOT / "agent-driven-design",
        DOCS / "agent-driven-design",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".env"),
    )

    # Generate visual diagram gallery
    lines = [
        "# Visual Diagram Gallery",
        "",
        "All hand-drawn Excalidraw-style architecture diagrams following [`visual-grammar.png`](img/visual-grammar.png).",
        "",
    ]
    for png in sorted((DOCS / "img").glob("*.png"), key=lambda p: p.name.lower()):
        title = png.stem.replace("-", " ").replace("_", " ").title()
        lines.append(f"## {title}")
        lines.append("")
        lines.append(f"![{title}](img/{png.name})")
        lines.append("")

    (DOCS / "gallery.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Prepared {DOCS} with {len(list((DOCS / 'img').glob('*.png')))} gallery diagrams.")


if __name__ == "__main__":
    main()
