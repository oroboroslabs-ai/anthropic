# OCP-1.0 conformance vectors

Twelve normative vectors for the Oroboros Containment Protocol. A conforming implementation
reproduces all twelve. Nothing here is advisory.

```bash
pip install cryptography
python run_vectors.py     # 12/12
```

## Normative construction

| Element | Value |
|---|---|
| KDF | HKDF-SHA-256 |
| Salt | `OCP-1.0` |
| Info | `label \|\| 0x00 \|\| context` |
| Labels | `OCP/room`, `OCP/path`, `OCP/epoch`, `OCP/msg`, `OCP/wrap` |
| AEAD | AES-256-GCM, 96-bit nonce, 128-bit tag |
| Frame header | `OHT1 · version · type · hop_limit · flags · epoch(u32) · nonce(12) · length(u16)` |
| AAD | the 26-byte header |

Key schedule: `K_room = HKDF(room_secret)`; `K_path = HKDF(K_room, path_id)`;
`K_epoch = HKDF(K_path, u32(window))`; `K_msg = HKDF(K_epoch, u64(counter))`.

Epoch rule: accept the current window and the previous one; reject older (V05–V07).

## Vectors

| ID | Kind | Checks |
|---|---|---|
| V01–V04 | key | the four derivation layers, 32-byte outputs |
| V05–V07 | epoch | current accepted, previous accepted, older rejected |
| V08–V10 | frame | DATA, DATA+flags, KEEPALIVE — SHA-256 of the frame and AEAD round-trip |
| V11–V12 | wrap | group key wrapped to two member X25519 keys — SHA-256 |

Deterministic inputs are in `vectors.json` (`inputs`): fixed room secret, path id, window,
counter, nonce, two member public keys, one ephemeral private key.

## Regenerate

```bash
python gen_vectors.py     # rewrites vectors.json from the inputs
python run_vectors.py     # must print 12/12
```

Regeneration is only for adding vectors; changing an existing expectation is a protocol revision,
not a maintenance task.

## Spec freeze

`SPEC.sha256` pins `core/protocol.html` at v1.0. Any edit to the specification changes the hash and
requires a version bump to v1.1 with a vector revision.

## Licence

Specification text and vectors: OAL-1.0 — private and noncommercial implementation free, commercial
by written agreement, credit required.
