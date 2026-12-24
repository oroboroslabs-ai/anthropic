# Physical Compression — OA-CX-2026-12-23

Public release. Measurements only. Model: GL-7 / glm-4-9b-4bit (6.70 GB shipped).
Rule: no ratio without its fidelity; no configuration without a rerun script.

## 1. Results

| Configuration | Payload | vs fp16 | vs shipped | Worst cos | Mean cos |
|---|---|---|---|---|---|
| int4 group-64 + zstd (mixed) | 5.32 GB | 2.05x | 1.26x | 0.967 | — |
| int3 group-64 + zstd | 1.70 GB | 6.40x | 3.93x | 0.905 | 0.984 |
| rank-16 SVD everywhere | 141.5 MB | 77.0x | 47x | **0.181** | 0.984 |
| policy v2 (embedding+head lossless) | **2.09 GB** | **5.22x** | **3.21x** | 0.899 | 0.986 |

Row three is the warning: 47x exists and the model is dead.

## 2. Where 277x lives (MEASURED physical body rate, not a bound)

Single matrices, rank 16, int8 factors + zstd:

| Tensor | Shape | r16 | r32 | r64 |
|---|---|---|---|---|
| Layer 0 QKV | 4096x2304 | 269.6x cos 0.966 | 130.7x 0.967 | 65.9x 0.969 |
| Layer 0 MLP up | 4096x13696 | 493.5x cos 0.900 | 242.3x 0.901 | 119.8x 0.902 |
| Layer 0 MLP down | 4096x6848 | 468.8x cos 0.898 | 234.5x 0.899 | 116.2x 0.901 |

Spectrum: sigma1 = 370,198, sigma2 = 8,775 (ratio 42); top-16 energy 93.2%.

## 3. Why the model caps it

Embedding + output head are 2.5 GB of 6.70 GB and are not low-rank.

| Choice | Payload | vs shipped | State |
|---|---|---|---|
| Compress everything, r16 | 141.5 MB | 47x | dead (embedding cos 0.18) |
| Embedding+head lossless | 2.09 GB | 3.21x | usable (worst cos 0.899) |

## 4. Fidelity

| Configuration | Mean | Median | Min | <0.95 | <0.90 |
|---|---|---|---|---|---|
| int3 group-64 | 0.9840 | 0.9894 | 0.9054 | 79 | 0 |
| policy v2 | 0.9855 | 1.0000 | 0.8986 | 159 | 54 |

Policy v2 byte-weighted cosine: 0.926.

## 5. Method

Rank: W (m x n) -> W approx U_r diag(S_r) V_r^T. Storage (m+n)*r*2 bytes at fp16, half at int8
with one scale per factor. Ratio m*n / ((m+n)*r).

Bits: group-64 quantisation, one fp16 scale per group, values clipped to range, zstd-9.

Policy v2: embedding lossless, head lossless, attention r16, MLP r64, norms and biases lossless.

phi basis: M[i,j] = phi^(-|i-j|)*cos(2*pi*i*j/64) is not orthogonal as written and does not invert.
Orthonormalised (QR) it equals DCT in practice: 2.80x cos 0.899 vs DCT 2.62x cos 0.897 at 1.0 sigma.

## 6. Reproduce

    python physical_compress.py            # int4 mixed      -> physical-card.json
    python physical_compress3.py           # int3 group-64   -> physical-card-int3.json
    python lowrank_compress.py --rank 16   # SVD everywhere  -> lowrank-card.json
    python lowrank_policy.py               # policy v2       -> policy-card.json

Hashes (prefix): physical-card 8932bd32, physical-card-int3 0bef6c6d, lowrank-card 47e58a94,
policy-card 7f36046e, lowrank_compress.py 7c5c1152, lowrank_policy.py e64fb458.

## 7. Limits

- Behaviour is not measured. Cosine is geometry, not capability.
- One model. Ratios are spectrum-dependent.
- No 300x at usable fidelity was found.
- Low-rank factorisation is public knowledge; the contribution is the measurement.

## 8. Ratio-fidelity curve (layer 0, rank search)

| Target | QKV | MLP up | MLP down | Model level |
|---|---|---|---|---|
| 277x | r16 0.965 | r16 0.900 | r16 0.898 | not reachable |
| 247x | r17 0.965 | r31 0.901 | r29 0.899 | not reachable |
| 147x | r28 0.967 | r55 0.902 | r48 0.900 | not reachable |
| 127x | r32 0.967 | r65 0.903 | r57 0.901 | not reachable |

The curve is flat: 277x to 127x moves cosine by about 0.002. The error floor is the
spectral tail, not the rank. No model-level row exists because embedding, output head
and 1-D tensors are stored lossless at ~2.0 GB, a hard floor of about 3.3x against the
shipped model.

### The MLP ceiling (layer 0)

| Rank | MLP up ratio | cos | MLP down ratio | cos |
|---|---|---|---|---|
| 48 | 161x | 0.902 | 157x | 0.901 |
| 64 | 121x | 0.903 | 118x | 0.902 |
| 128 | 61x | 0.906 | 59x | 0.906 |
| 256 | 30x | 0.912 | 29x | 0.912 |

Verdict on 127-147x: not viable. The MLP is two-thirds of the weights and plateaus at
cosine 0.91 even at 30x. At equal size int3 wins outright: 1.70 GB at mean 0.984 vs 2.05 GB
at 0.900. Rank truncation is the wrong tool for this model.

## Links

- Results: https://oroboroslabs-ai.github.io/anthropic/compression/
- Method: https://oroboroslabs-ai.github.io/anthropic/compression/method.html
- Standard: https://oroboroslabs-ai.github.io/anthropic/compression/standard.html
- Evidence: https://oroboroslabs-ai.github.io/anthropic/evidence.html
- Protocol: https://oroboroslabs-ai.github.io/anthropic/core/protocol.html