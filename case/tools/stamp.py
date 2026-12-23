"""Append records to a hash chain and emit .sha256 sidecars.

    python stamp.py                 # stamp case/records/*.json
    python stamp.py file.json ...

The chain is local and append-only: each entry carries the previous entry's hash,
so removing or editing a record breaks the chain at that point. If `ots` is on
PATH, an OpenTimestamps proof is also created; otherwise the chain and sidecar
are the available proof.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "records"
CHAIN = RECORDS / "CHAIN.jsonl"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def last_hash() -> str:
    if not CHAIN.exists():
        return "0" * 64
    last = None
    for line in CHAIN.read_text(encoding="utf-8").splitlines():
        if line.strip():
            last = line
    return json.loads(last)["hash"] if last else "0" * 64


def stamp(path: Path) -> dict:
    digest = sha256(path)
    entry = {
        "seq": sum(1 for _ in CHAIN.open(encoding="utf-8")) + 1 if CHAIN.exists() else 1,
        "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "bytes": path.stat().st_size,
        "sha256": digest,
        "prev": last_hash(),
    }
    entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()

    CHAIN.parent.mkdir(parents=True, exist_ok=True)
    with CHAIN.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")

    sidecar = path.with_suffix(path.suffix + ".sha256")
    sidecar.write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    if shutil.which("ots"):
        subprocess.run(["ots", "stamp", str(path)], check=False)
        entry["ots"] = True
    return entry


def main() -> int:
    targets = [Path(a) for a in sys.argv[1:]] or sorted(RECORDS.glob("*.json"))
    targets = [p for p in targets if p.name != "CHAIN.jsonl"]
    if not targets:
        print("no records")
        return 1
    for path in targets:
        if not path.exists():
            print(f"missing: {path}")
            continue
        e = stamp(path)
        print(f"{e['seq']:>3}  {e['sha256'][:16]}  {path.name}")
    print(f"chain: {CHAIN}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
