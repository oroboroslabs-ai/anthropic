"""OCX-1.0 — Open Compression Evidence. Validator for compression claim cards."""
import json, sys, hashlib
from pathlib import Path

FP16 = 10898054458
SHIPPED = 6695645472
VOCAB_MIN = 0.95
TIERS = ("measured", "viable", "certified")

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

META = ("nested_", "absmax", ".scale", "zeros")

def stats(idx):
    idx = {k: v for k, v in idx.items()
           if not any(m in k for m in META)}
    cs = [v["cos"] for v in idx.values()]
    ins = [v["in_bytes"] for v in idx.values()]
    outs = [v["out_bytes"] for v in idx.values()]
    s = sorted(cs); n = len(cs)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    bw = sum(c * i for c, i in zip(cs, ins)) / sum(ins)
    return dict(mean=sum(cs) / n, median=med, min=min(cs), max=max(cs),
                below_095=sum(1 for c in cs if c < 0.95),
                below_090=sum(1 for c in cs if c < 0.90),
                byte_weighted=bw)

def check(card, root):
    fails, notes = [], []
    def req(k, where=()):
        v = card
        for kk in where:
            v = v.get(kk, {}) if isinstance(v, dict) else {}
        if k not in v:
            fails.append(f"R1 missing field: {'.'.join(where + (k,))}")
            return None
        return v[k]
    for k in ("ocx_version", "id", "date", "method", "scope", "tensors",
              "denominators", "payload_bytes", "fidelity", "index", "index_sha256",
              "scripts", "verdict"):
        req(k)
    if fails:
        return fails, notes, "invalid"

    if card.get("measurement_domain") != "weights":
        fails.append("R8 measurement_domain must be 'weights' - codes are not weights")
    if card["ocx_version"] != "1.0":
        fails.append("R1 ocx_version must be 1.0")
    if card["scope"] not in ("model", "matrix"):
        fails.append("R1 scope must be model or matrix")
    if card["scope"] == "matrix" and not card.get("matrix"):
        fails.append("R1 matrix cards must name the tensor")

    idx_path = Path(root) / card["index"]
    if not idx_path.exists():
        fails.append(f"R2 index not found: {card['index']}")
        return fails, notes, "invalid"
    if sha(idx_path) != card["index_sha256"]:
        fails.append("R2 index_sha256 does not match the index file")

    idx = load(idx_path)
    st = stats(idx)
    total_out = sum(v["out_bytes"] for v in idx.values())

    if card["tensors"] != len(idx):
        fails.append(f"R2 tensor count {card['tensors']} != index entries {len(idx)}")
    if card["payload_bytes"] != total_out:
        fails.append(f"R2 payload_bytes {card['payload_bytes']} != sum(index out_bytes) {total_out}")

    for name, denom in (("vs_fp16", card["denominators"].get("fp16_bytes")),
                        ("vs_shipped", card["denominators"].get("shipped_bytes"))):
        got = card["denominators"].get(name)
        if got is None:
            fails.append(f"R3 missing denominator {name}")
        elif abs(got - denom / card["payload_bytes"]) > 0.01:
            fails.append(f"R3 {name} {got} != recomputed {denom / card['payload_bytes']:.3f}")

    f = card["fidelity"]
    for k, key in (("mean", "mean"), ("median", "median"), ("min", "min")):
        if abs(f.get(k, -1) - st[key]) > 5e-4:
            fails.append(f"R4 fidelity.{k} {f.get(k)} != recomputed {st[key]:.4f}")
    for k in ("below_095", "below_090"):
        if f.get(k) != st[k]:
            fails.append(f"R4 fidelity.{k} {f.get(k)} != recomputed {st[k]}")

    if card["scope"] == "model":
        crit = card.get("critical_tensors", {})
        for name in ("embedding", "output_head"):
            v = crit.get(name)
            if v is None:
                fails.append(f"R6 critical_tensors.{name} missing (vocabulary rule)")
            elif v < VOCAB_MIN:
                fails.append(f"R6 critical_tensors.{name} {v:.3f} < {VOCAB_MIN} "
                             f"(vocabulary rule - not a model-level claim)")

    v = card["verdict"]
    tier = v.get("tier", "measured")
    if tier not in TIERS:
        fails.append("R7 unknown tier")
    if tier in ("viable", "certified"):
        b = v.get("behaviour", {})
        if b.get("passed") is not True or not b.get("suite") or not b.get("suite_sha256"):
            fails.append("R7 viable/certified requires behaviour.passed=true with suite and suite_sha256")
    if tier == "certified":
        r = v.get("reproduction", {})
        if not r.get("by") or not r.get("card_sha256"):
            fails.append("R7 certified requires independent reproduction by + card_sha256")

    if fails:
        return fails, notes, "fail"
    return fails, notes, tier

def main(paths):
    ok = True
    print(f"{'CARD':34} {'PAYLOAD':>12} {'x shipped':>10} {'MIN COS':>8}  TIER")
    for p in paths:
        card = load(p)
        expect_fail = bool(card.get("expect_fail"))
        fails, notes, tier = check(card, Path("."))
        if fails and expect_fail:
            print(f"{card.get('id','?'):34} {'-':>12} {'-':>10} {'-':>8}  REJECTED (expected)")
            print(f"    ok: caught {len(fails)} rule breach(es)")
            continue
        if fails:
            ok = False
            print(f"{card.get('id','?'):34} {'-':>12} {'-':>10} {'-':>8}  FAIL")
            for m in fails:
                print(f"    ! {m}")
        elif expect_fail:
            ok = False
            print(f"{card.get('id','?'):34} expects rejection but passed")
        else:
            print(f"{card['id']:34} {card['payload_bytes']/1e9:11.2f}G "
                  f"{card['denominators']['vs_shipped']:9.2f}x {card['fidelity']['min']:8.4f}  {tier.upper()}")
    print("\nOCX-1.0:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or sorted(str(p) for p in Path("cards").glob("*.json"))))

