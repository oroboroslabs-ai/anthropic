# OCP-1.0 quickstart — implement a compatible frame in thirty minutes

The protocol is small on purpose. Four derivations, one header, one AEAD call. If you can run the
two reference files in this folder, you have implemented it.

```bash
pip install cryptography
python reference_server.py            # terminal 1
python reference_client.py "hello ocp" # terminal 2  ->  hello ocp ack
python run_vectors.py                  # 12/12
```

## 1 · Derive the four keys

```python
K_room  = HKDF-SHA256(secret=room_secret, salt=b"OCP-1.0", info=b"OCP/room")
K_path  = HKDF-SHA256(secret=K_room,      salt=b"OCP-1.0", info=b"OCP/path"  + b"\x00" + path_id)
K_epoch = HKDF-SHA256(secret=K_path,      salt=b"OCP-1.0", info=b"OCP/epoch"+ b"\x00" + u32(window))
K_msg   = HKDF-SHA256(secret=K_epoch,     salt=b"OCP-1.0", info=b"OCP/msg"  + b"\x00" + u64(counter))
```

32-byte outputs. `info` is always `label || 0x00 || context`.

## 2 · Build the header

```
OHT1 | 0x01 | type | hop_limit | flags | epoch(u32, big-endian) | nonce(12) | length(u16, big-endian)
  4      1      1         1         1            4                    12             2          = 26 bytes
```

## 3 · Seal the frame

AES-256-GCM with `K_msg`, the 12-byte nonce, and **the 26-byte header as additional data**. Append
the 16-byte tag. `frame = header || ciphertext || tag`.

If you omit the header from the AAD, your frames will fail against the vectors — that is the most
common mistake.

## 4 · Send and receive

The reference binding is TCP: write the frame, the peer reads 26 bytes, parses `length`, reads
`length + 16` more, opens it with its own `K_msg`.

## 5 · Respect the epoch

Accept the current window and the previous one; reject older frames. V05–V07 pin this.

## Acceptance

- `run_vectors.py` prints **12/12**.
- Your client against the reference server prints **hello ocp ack**.
- Your server against the reference client returns the same.

That is compatibility. The mark is separate: see `TRADEMARK.md`.
