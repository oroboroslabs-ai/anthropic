"""OCP-1.0 reference client — sends one frame, prints the reply.

    python reference_client.py "hello ocp"
"""
from __future__ import annotations

import socket, struct, sys

import ocp

HOST, PORT = "127.0.0.1", 8791
ROOM = bytes(range(32))
PATH = b"path-0001"
WINDOW = 1234


def keys(counter: int) -> bytes:
    k_room = ocp.room_key(ROOM)
    k_path = ocp.path_key(k_room, PATH)
    k_epoch = ocp.epoch_key(k_path, WINDOW)
    return ocp.message_key(k_epoch, counter)


def recv_frame(sock: socket.socket) -> bytes:
    hdr = b""
    while len(hdr) < 26:
        chunk = sock.recv(26 - len(hdr))
        if not chunk:
            return b""
        hdr += chunk
    (length,) = struct.unpack(">H", hdr[24:26])
    body = b""
    while len(body) < length + 16:
        chunk = sock.recv(length + 16 - len(body))
        if not chunk:
            break
        body += chunk
    return hdr + body


def main() -> int:
    text = (" ".join(sys.argv[1:]) or "hello ocp").encode()
    nonce = bytes.fromhex("000102030405060708090a0b")
    frame = ocp.frame(ocp.TYPE["DATA"], 32, 0, WINDOW, nonce, keys(1), text)
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(frame)
        reply = recv_frame(sock)
    if not reply:
        print("no reply")
        return 1
    print(ocp.open_frame(reply, keys(2)).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
