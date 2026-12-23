"""Run the 12 OCP-1.0 conformance vectors. Expected output: 12/12."""
import hashlib, json, sys
from pathlib import Path

import ocp
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

V = json.loads(Path(__file__).with_name("vectors.json").read_text(encoding="utf-8"))
i = V["inputs"]
room = bytes.fromhex(i["room_secret"]); path_id = bytes.fromhex(i["path_id"])
window = i["window"]; counter = i["counter"]; nonce = bytes.fromhex(i["nonce"])
k_room = ocp.room_key(room); k_path = ocp.path_key(k_room, path_id)
k_epoch = ocp.epoch_key(k_path, window); k_msg = ocp.message_key(k_epoch, counter)
keys = {"room": k_room, "path": k_path, "epoch": k_epoch, "msg": k_msg}
frames = [
    ocp.frame(ocp.TYPE["DATA"], 32, 0, window, nonce, k_msg, b"hello ocp"),
    ocp.frame(ocp.TYPE["DATA"], 32, 1, window, nonce, k_msg, b"flags"),
    ocp.frame(ocp.TYPE["KEEPALIVE"], 32, 0, window, nonce, k_msg, b""),
]
eph = bytes.fromhex(i["eph_priv"])
wraps = [ocp.wrap(k_room, bytes.fromhex(p), eph, nonce) for p in i["member_pubs"]]

passed = 0
for v in V["vectors"]:
    k = v["kind"]
    if k == "key":
        got = keys[v["layer"]].hex()
    elif k == "epoch":
        got = ocp.epoch_accept(v["current"], v["frame"])
    elif k == "frame":
        got = hashlib.sha256(frames[v["index"]]).hexdigest()
        # round-trip check as well
        assert ocp.open_frame(frames[v["index"]], k_msg) is not None
    elif k == "wrap":
        got = hashlib.sha256(wraps[v["index"]]).hexdigest()
    else:
        got = None
    ok = got == v["expect"]
    passed += ok
    print(f"{v['id']}  {'PASS' if ok else 'FAIL'}  {k}" + ("" if ok else f"  got={got} want={v['expect']}"))

total = len(V["vectors"])
print(f"\n{passed}/{total}")
sys.exit(0 if passed == total else 1)
