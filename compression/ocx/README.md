# OCX-1.0 — Open Compression Evidence

A compression claim is a claim. OCX-1.0 makes it checkable.

    python ocx.py cards/*.json

Exit code 0 means every card validates, or was correctly rejected as a negative control.

## What a card must contain

- payload bytes written to disk
- two denominators: fp16 and the model as shipped
- six fidelity statistics recomputed from the per-tensor index
- the index and its SHA-256
- the script and its SHA-256
- scope: `model` or `matrix`
- for model scope: embedding and output head cosine (vocabulary rule, >= 0.95)
- tier: `measured`, `viable` (behaviour pass hashed), `certified` (independent reproduction)

## Rules

| Rule | Check |
|---|---|
| R1 | required fields, version, scope, matrix name |
| R2 | payload equals sum of index output bytes; count; index hash |
| R3 | both denominators recompute within 0.01 |
| R4 | fidelity statistics recompute within 5e-4 |
| R5 | scope honesty: matrix ratios may not be sold as model ratios |
| R6 | vocabulary rule: embedding and head cosine >= 0.95 at model scope |
| R7 | tier gates: behaviour pass for VIABLE, reproduction for CERTIFIED |

## Files

- `ocx.py` — validator (reference implementation)
- `schema.json` — JSON Schema draft-07
- `cards/` — four cards, one of which is a deliberate negative control
- `indexes/` — the per-tensor indexes the cards are computed from

## The negative control

`cards/ocx-2026-12-23-lowrank.json` reports 47x and is rejected by R6: embedding cosine
0.181, output head 0.257. It stays in the repository so the standard can be seen
rejecting its own authors.

## Versioning

OCX-1.0 is frozen. Any change is v1.1, with v1.0 kept available.

Published at https://oroboroslabs-ai.github.io/anthropic/compression/standard.html