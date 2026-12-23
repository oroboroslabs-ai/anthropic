# OCP-1.0 — standard status

**Document:** Oroboros Containment Protocol, version 1.0
**Status:** published specification, frozen
**Frozen:** 2026-12-23 · `core/protocol.html` SHA-256 `7bfee96d…` (see `SPEC.sha256`)
**Normative companions:** `vectors.json`, `run_vectors.py`, `QUICKSTART.md`
**Licence:** OAL-1.0 — private and noncommercial implementation free; commercial by written agreement; credit required

## What "standard" means here

1. **Stable text.** The specification is frozen at v1.0. Edits require v1.1 and a vector revision.
2. **Testable compatibility.** Twelve vectors, a runner, and a reference client and server. A third
   party can prove conformance without the authors' code.
3. **Open implementation.** Anyone may implement. No membership, no partner, no permission.
4. **A mark with teeth.** `OCP-1 Compatible` is granted on passing conformance plus written
   permission; the mark is separate from the licence.

## Change control

- Editorial fixes: v1.0.x, no vector change.
- Behavioural changes: v1.1, new vectors, old vectors keep their meaning.
- Removal of a requirement: major version.

## Submission path

- Independent specification, published and versioned here.
- Next: an IETF individual draft (`draft-*`) so the text enters the public standards record without a
  sponsor, and an OSI licence-review note if the OAL terms are offered for standardisation.
- Citation: “Oroboros Containment Protocol (OCP-1.0), Oroboros / Anthropic, 2026-12-23.”

## Conformance

`python run_vectors.py` → 12/12. `reference_client.py "hello ocp"` against `reference_server.py` →
`hello ocp ack`. Those two commands are the whole acceptance test.
