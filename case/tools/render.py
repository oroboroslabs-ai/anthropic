"""Render record tables into the white pages.

Marked regions are replaced from the JSON records, so a number on a page cannot
drift from the evidence behind it.

    python render.py            # rewrite marked blocks in place
    python render.py --check    # exit 1 if a page is out of date
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
RECORDS = CASE / "records"


def load(name: str) -> dict:
    return json.loads((RECORDS / name).read_text(encoding="utf-8"))


def bench_table() -> str:
    rec = load("forge-bench-2026-12-22.json")
    suites = {s["name"]: s for s in rec["suites"]}
    labels = {
        "text-instruction-10": ("Text, 10 items", "rule-based, exact format"),
        "cwe-cpp-5-strict": ("C++/CWE, 5 tasks", "compiled, printed exactly the expected value"),
        "cwe-cpp-5-value": ("C++/CWE, 5 tasks, value", "expected value present in output"),
    }
    rows = []
    for key in ("text-instruction-10", "cwe-cpp-5-strict", "cwe-cpp-5-value"):
        s = suites[key]
        label, scoring = labels[key]
        cells = []
        for build in ("v1", "v2", "v3", "7b"):
            val = s.get(build)
            cells.append(f'<td class="c">{val if val is not None else "—"}/{s["total"]}</td>')
        rows.append(f'            <tr><td>{label}</td>' + "".join(cells) + f'<td>{scoring}</td></tr>')
    return (
        '        <table class="ep-table">\n'
        '          <thead><tr><th>Suite</th><th class="c">v1</th><th class="c">v2</th>'
        '<th class="c">v3</th><th class="c">7B</th><th>Scoring</th></tr></thead>\n'
        '          <tbody>\n' + "\n".join(rows) + "\n          </tbody>\n        </table>"
    )


def run_table() -> str:
    rec = load("forge-2026-12-22.json")
    rows = []
    for st in rec["stages"]:
        rows.append(
            f'            <tr><td class="c ep-mono">{st["stage"]}</td><td>{st["model"]}</td>'
            f'<td class="c ep-mono">{st["id"]}</td><td class="c">{st["seconds"]} s</td></tr>'
        )
    return (
        '        <table class="ep-table">\n'
        '          <thead><tr><th class="c">Stage</th><th>Model built</th>'
        '<th class="c">Digest</th><th class="c">Time</th></tr></thead>\n'
        '          <tbody>\n' + "\n".join(rows) + "\n          </tbody>\n        </table>"
    )


TARGETS = [
    (CASE / "self-improvement.html", "bench", bench_table),
    (CASE / "ai-building.html", "run", run_table),
]


def replace_block(text: str, key: str, block: str) -> str:
    start = f"<!-- RECORD:{key}:start -->"
    end = f"<!-- RECORD:{key}:end -->"
    if start not in text or end not in text:
        raise SystemExit(f"markers for {key} not found")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{block}\n        {end}{tail}"


def main() -> int:
    check = "--check" in sys.argv
    stale = []
    for path, key, fn in TARGETS:
        text = path.read_text(encoding="utf-8")
        block = fn()
        new = replace_block(text, key, block)
        if new != text:
            stale.append(path.name)
            if not check:
                path.write_text(new, encoding="utf-8")
                print(f"rendered {key} -> {path.name}")
    if check and stale:
        print("out of date: " + ", ".join(stale))
        return 1
    if not stale:
        print("up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
