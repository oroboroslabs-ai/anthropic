"""OCP-1.0 reference primitives — normative for the conformance vectors.

HKDF-SHA-256, salt b"OCP-1.0", info = ASCII label || 0x00 || context.
AES-256-GCM, 96-bit nonce, 128-bit tag.
Frame header: MAGIC "OHT1" | VERSION 0x01 | TYPE | HOP_LIMIT | FLAGS | EPOCH u32 | NONCE 12 | LENGTH u16
"""
from __future__ import annotations

import struct

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

SALT = b"OCP-1.0"
MAGIC = b"OHT1"
VERSION = 0x01
TYPE = {"HELLO": 0x01, "PATH_INIT": 0x02, "PATH_ACK": 0x03, "DATA": 0x10, "REKEY": 0x11, "KEEPALIVE": 0x20, "CLOSE": 0x21}


def derive(ikm: bytes, label: str, context: bytes = b"") -> bytes:
    info = label.encode() + b"\x00" + context
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=SALT, info=info).derive(ikm)


def room_key(room_secret: bytes) -> bytes:
    return derive(room_secret, "OCP/room")


def path_key(k_room: bytes, path_id: bytes) -> bytes:
    return derive(k_room, "OCP/path", path_id)


def epoch_key(k_path: bytes, window: int) -> bytes:
    return derive(k_path, "OCP/epoch", struct.pack(">I", window))


def message_key(k_epoch: bytes, counter: int) -> bytes:
    return derive(k_epoch, "OCP/msg", struct.pack(">Q", counter))


def header(msg_type: int, hop_limit: int, flags: int, epoch: int, nonce: bytes, length: int) -> bytes:
    assert len(nonce) == 12
    return MAGIC + bytes([VERSION, msg_type, hop_limit, flags]) + struct.pack(">I", epoch) + nonce + struct.pack(">H", length)


def frame(msg_type: int, hop_limit: int, flags: int, epoch: int, nonce: bytes, key: bytes, payload: bytes) -> bytes:
    hdr = header(msg_type, hop_limit, flags, epoch, nonce, len(payload))
    ct = AESGCM(key).encrypt(nonce, payload, hdr)
    return hdr + ct


def open_frame(data: bytes, key: bytes) -> bytes:
    hdr, ct = data[:26], data[26:]
    nonce = hdr[12:24]
    return AESGCM(key).decrypt(nonce, ct, hdr)


def epoch_accept(current: int, frame_epoch: int, max_back: int = 1) -> bool:
    """Accept current and up to `max_back` previous epochs; reject older."""
    return 0 <= current - frame_epoch <= max_back

# --- key wrap -------------------------------------------------------------

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey


def wrap(group_key: bytes, member_pub: bytes, eph_priv: bytes, nonce: bytes) -> bytes:
    """Wrap a group key to a member. Returns eph_pub || nonce || ciphertext."""
    sk = X25519PrivateKey.from_private_bytes(eph_priv)
    ephemeral_pub = sk.public_key().public_bytes_raw()
    shared = sk.exchange(X25519PublicKey.from_public_bytes(member_pub))
    k = derive(shared, "OCP/wrap", ephemeral_pub + member_pub)
    ct = AESGCM(k).encrypt(nonce, group_key, ephemeral_pub + member_pub)
    return ephemeral_pub + nonce + ct