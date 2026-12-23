"""Generate the 12 normative conformance vectors for OCP-1.0."""
import hashlib, json
from pathlib import Path

import ocp
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

OUT = Path(__file__).with_name("vectors.json")

room_secret = bytes(range(32))
path_id = b"path-0001"
window = 1234
counter = 1

k_room = ocp.room_key(room_secret)
k_path = ocp.path_key(k_room, path_id)
k_epoch = ocp.epoch_key(k_path, window)
k_msg = ocp.message_key(k_epoch, counter)

nonce = bytes.fromhex("000102030405060708090a0b")
frames = [
    ocp.frame(ocp.TYPE["DATA"], 32, 0, window, nonce, k_msg, b"hello ocp"),
    ocp.frame(ocp.TYPE["DATA"], 32, 1, window, nonce, k_msg, b"flags"),
    ocp.frame(ocp.TYPE["KEEPALIVE"], 32, 0, window, nonce, k_msg, b""),
]

members = [hashlib.sha256(b"member-a").digest(), hashlib.sha256(b"member-b").digest()]
eph = hashlib.sha256(b"eph-1").digest()
pubs = [X25519PrivateKey.from_private_bytes(m).public_key().public_bytes_raw() for m in members]
wraps = [ocp.wrap(k_room, p, eph, nonce) for p in pubs]

vectors = {
    "document": "OCP-1.0 conformance vectors",
    "construction": {
        "kdf": "HKDF-SHA-256", "salt": ocp.SALT.decode(),
        "info": "label || 0x00 || context", "aead": "AES-256-GCM", "nonce_bits": 96,
    },
    "inputs": {
        "room_secret": room_secret.hex(), "path_id": path_id.hex(), "window": window,
        "counter": counter, "nonce": nonce.hex(),
        "member_pubs": [p.hex() for p in pubs], "eph_priv": eph.hex(),
    },
    "vectors": [
        {"id": "V01", "kind": "key", "layer": "room",  "expect": k_room.hex()},
        {"id": "V02", "kind": "key", "layer": "path",  "expect": k_path.hex()},
        {"id": "V03", "kind": "key", "layer": "epoch", "expect": k_epoch.hex()},
        {"id": "V04", "kind": "key", "layer": "msg",   "expect": k_msg.hex()},
        {"id": "V05", "kind": "epoch", "current": window, "frame": window,     "expect": True},
        {"id": "V06", "kind": "epoch", "current": window, "frame": window - 1, "expect": True},
        {"id": "V07", "kind": "epoch", "current": window, "frame": window - 2, "expect": False},
        {"id": "V08", "kind": "frame", "index": 0, "expect": hashlib.sha256(frames[0]).hexdigest()},
        {"id": "V09", "kind": "frame", "index": 1, "expect": hashlib.sha256(frames[1]).hexdigest()},
        {"id": "V10", "kind": "frame", "index": 2, "expect": hashlib.sha256(frames[2]).hexdigest()},
        {"id": "V11", "kind": "wrap", "index": 0, "expect": hashlib.sha256(wraps[0]).hexdigest()},
        {"id": "V12", "kind": "wrap", "index": 1, "expect": hashlib.sha256(wraps[1]).hexdigest()},
    ],
}
OUT.write_text(json.dumps(vectors, indent=2) + "\n", encoding="utf-8")
print(f"wrote {OUT} with {len(vectors['vectors'])} vectors")
