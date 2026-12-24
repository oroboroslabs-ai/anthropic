# Three-stage compression — 2026-12-24

The compressor now runs in three sequential stages. SVD, int8, and zstd are no longer fused onto the original matrix in one shot.

## Method

Our compressor (rank-16 SVD → int8 factors → zstd) is applied three times. Stage 2 compresses the residual of stage 1's stored reconstruction. Stage 3 compresses the residual of stage 2.

Stock GLM-5.3-Flash shards stay read-only.

## Flash blk.0, residual 3-stage (`flash-stage3.json`)

| Tensor | Stage-3 stored cos | Stage-3 ratio vs fp16 | One-shot r48 stored cos |
|---|---:|---:|---:|
| attn_q | 0.2902 | 143.2× | 0.2927 |
| attn_k | 0.2813 | 143.1× | 0.2832 |
| attn_v | 0.2324 | 142.7× | 0.2332 |
| attn_output | 0.1667 | 144.9× | 0.1678 |
| ffn_up | 0.1505 | 151.0× | 0.1505 |
| ffn_down | 0.1344 | 160.8× | 0.1351 |
| ffn_gate | 0.1642 | 159.6× | 0.1647 |

Mean stored cosine after three stages: **0.2028**. Mean ratio: **149.3×**. CUDA, 46.9 s.

attn_q per stage: cos 0.2023 → 0.2550 → 0.2902. Residual energy after stage 3: 0.9567 of the original.

## Sequential nested stack (`flash-nested3.json`)

Stage 1 group-int8 of the dequant weight: mean cosine **1.0**, ~2.14×.
Stage 2 nested absmax of those scales: cosine **1.0**.
Stage 3 SVD-16 of the stage-1 codes: mean code cosine **0.133**, mean weight cosine **0.1269**.

## Control — GLM-4-9B nested NF4 QKV codes (`glm4-stage3-control.json`)

Same residual triple, layer-0 `query_key_value.weight` codes, shape 4096×2304.

| Stage | Ratio vs fp16 | Stored cosine |
|---|---:|---:|
| 1 | 258.6× | 0.9652 |
| 2 | 122.6× | 0.9666 |
| 3 | 80.0× | 0.9679 |

Stage 1 is the 277×-class body rate. Stages 2 and 3 spend bytes for 0.0027 more cosine.

## Scripts

- `flash_stage3.py` — residual triple
- `flash_nested3.py` — nested sequential stack
- `glm4_stage3_control.py` — same residual triple on GLM-4-9B nested NF4 codes
