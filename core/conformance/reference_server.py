"""OCP-1.0 reference echo server — the quickstart target.

Binds 127.0.0.1:8791. Reads one OCP frame per connection, opens it with K_msg,
and replies with a DATA frame carrying the same payload plus " ack".

    python reference_server.py
"""
from __future__ import annotations

import socket, struct, sys

import ocp

HOST, PORT = "127.0.0.1", 8791
ROOM = bytes(range(32))
PATH = b"path-0001"
WINDOW = 1234


def keys(counter: int = 1) -> bytes:
    k_room = ocp.room_key(ROOM)
    k_path = ocp.path_key(k_room, PATH)
    k_epoch = ocp.epoch_key(k_path, WINDOW)
    return ocp.message_key(k_epoch, counter)


def recv_frame(conn: socket.socket) -> bytes:
    hdr = b""
    while len(hdr) < 26:
        chunk = conn.recv(26 - len(hdr))
        if not chunk:
            return b""
        hdr += chunk
    (length,) = struct.unpack(">H", hdr[24:26])
    body = b""
    while len(body) < length + 16:
        chunk = conn.recv(length + 16 - len(body))
        if not chunk:
            break
        body += chunk
    return hdr + body


def main() -> int:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(4)
    print(f"ocp echo server on {HOST}:{PORT} · window {WINDOW}", flush=True)
    while True:
        conn, _ = srv.accept()
        with conn:
            data = recv_frame(conn)
            if not data:
                continue
            try:
                payload = ocp.open_frame(data, keys(1))
            except Exception as exc:
                print(f"refused: {exc}", flush=True)
                continue
            reply = payload + b" ack"
            nonce = bytes(12)
            out = ocp.frame(ocp.TYPE["DATA"], 32, 0, WINDOW, nonce, keys(2), reply)
            conn.sendall(out)
            print(f"echo {payload!r} -> {reply!r}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
