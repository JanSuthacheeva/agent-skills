"""Check a run's review pages: rendered by archify, style, external loads, size.

Usage: python check_pages.py <run_dir>
Checks <run_dir>/outputs/files, prints JSON {"pages": [...], "ok": bool}
and writes it to <run_dir>/pages.json.
"""

import json
import re
import sys
from pathlib import Path
from typing import TypedDict

ARTIFACT_LIMIT = 16 * 1024 * 1024

LOAD = re.compile(
    r"""\bsrc\s*=\s*["']?(https?://[^"'\s>]+)"""
    r"""|<link\b[^>]*?\bhref\s*=\s*["']?(https?://[^"'\s>]+)"""
    r"""|url\(\s*["']?(https?://[^"')\s]+)""",
    re.IGNORECASE,
)
STYLE = re.compile(r"^@meta\b.*?\bstyle=(\S+)", re.MULTILINE)


class PageReport(TypedDict):
    page: str
    archify: bool
    style: str | None
    bytes: int
    external: list[str]
    fits: bool


def rendered_pages(root: Path, passing: bool = True) -> dict[Path, Path]:
    pages = {}
    for receipt in root.rglob("*.finalize.json"):
        try:
            data = json.loads(receipt.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if passing and data.get("status") != "pass":
            continue
        page = receipt.parent / Path(data["artifact"]["path"]).name
        draft = receipt.parent / Path(data["specification"]["path"]).name
        if page.is_file():
            pages[page] = draft
    return pages


def external_loads(html: str) -> list[str]:
    return sorted({next(g for g in m.groups() if g) for m in LOAD.finditer(html)})


def page_report(page: Path, draft: Path | None) -> PageReport:
    size = page.stat().st_size
    style = None
    if draft and draft.is_file():
        found = STYLE.search(draft.read_text(errors="ignore"))
        style = found.group(1) if found else None
    return {
        "page": str(page),
        "archify": draft is not None,
        "style": style,
        "bytes": size,
        "external": external_loads(page.read_text(errors="ignore")),
        "fits": size <= ARTIFACT_LIMIT,
    }


def main() -> None:
    run = Path(sys.argv[1])
    root = run / "outputs" / "files"
    drafts = rendered_pages(root)
    reports = []
    for page in sorted(root.rglob("*.html")):
        report = page_report(page, drafts.get(page))
        report["page"] = str(page.relative_to(root))
        reports.append(report)
    ok = bool(reports) and all(
        r["archify"] and r["style"] == "clean" and not r["external"] and r["fits"]
        for r in reports
    )
    result = json.dumps({"pages": reports, "ok": ok}, indent=2)
    print(result)
    (run / "pages.json").write_text(result + "\n")


if __name__ == "__main__":
    main()
