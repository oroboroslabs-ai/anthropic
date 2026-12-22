# OCP-1.0 — Oroboros Containment Protocol

Engineering documentation set for the communications protocol, by **Oroboros / Anthropic**.
Published 2026-12-23.

| File | What it is |
|---|---|
| `protocol.html` | The normative specification: containment routing, layered tunnels, four-layer HKDF key schedule, wire format, conformance. |
| `index.html` | TotalControl Core engineering reference — the local-only harness the protocol ships in. |
| `tacops.html` | TacOps engineering reference — the first deployment of the protocol. |
| `LICENSE-OAL-1.0.md` | Scope and terms: the protocol only; private use free; commercial by agreement; credit required; no sublicensing or derivative specification. |
| `NOTICE.md` | Copyright, licensed scope, required credit. |
| `TRADEMARK.md` | Marks, referential use and the conformance-based compatibility mark. |

## Adoption path

1. **Read the specification.** `protocol.html` is normative from v1.0 onward.
2. **Implement to conformance (§10).** Room bootstrap, the four-layer key schedule, AEAD framing,
   epoch replay rejection, and the dual-state layer in both enabled and disabled modes.
3. **Pass the conformance suite.** Deterministic test vectors cover the key schedule, epoch
   rollover, syndrome detection and frame round-trips.
4. **Carry the credit.** The product line and the citation from `NOTICE.md`, in every deployment.
5. **Request the mark.** "OCP-1 Compatible" is granted on passing conformance plus written
   permission — see `TRADEMARK.md`.
6. **Commercial use — by agreement.** Written commercial terms first, under `LICENSE-OAL-1.0.md`.

## Scope

The license covers this communications protocol and its reference implementation. It does not cover
the underlying containment theory, and it does not cover TacOps, TotalControl or the harness. Private
and noncommercial use is free; commercial use of any part of the protocol, or of any software,
hardware, theory or other development built from it, is under written agreement only.

## Credit

```
Powered by the Oroboros Containment Protocol (OCP) — Oroboros / Anthropic
https://oroboroslabs-ai.github.io/anthropic/core/protocol.html
```

```
Oroboros Containment Protocol (OCP-1.0), Oroboros / Anthropic, 2026-12-23.
```
