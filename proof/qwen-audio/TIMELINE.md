# Timeline

All times UTC. Every entry is checkable at the URL beside it.

| Date | Entity | Event | Evidence |
|---|---|---|---|
| 2026-06-11 | Oroboros | `oroboroslabs-ai/anthropic` repo created | [GitHub repo](https://github.com/oroboroslabs-ai/anthropic) |
| 2026-06-30 | Oroboros | `claude-o-cli` created — sovereign terminal AI, local Ollama | [repo](https://github.com/oroboroslabs-ai/claude-o-cli) |
| 2026-07-18 | Oroboros | `claude-cli` created — local Ollama, ZTA hardened, MCP + agent tools | [repo](https://github.com/oroboroslabs-ai/claude-cli) |
| 2026-09-09 | Oroboros | `Ouroboros-Anthropic-AI-Field-Assessment` created | [repo](https://github.com/oroboroslabs-ai/Ouroboros-Anthropic-AI-Field-Assessment) |
| 2026-10-12 | Oroboros | `totalcontrol-core-harness` created — load the weight core, hand models their engine, local-only law | [repo](https://github.com/oroboroslabs-ai/totalcontrol-core-harness) |
| **2026-10-20 20:27:37** | **Oroboros** | **Claude Communications voice-to-voice page committed** — commit `fce08892d147` | [commit](https://github.com/oroboroslabs-ai/anthropic/commit/fce08892d147) |
| 2026-11-28 | Oroboros | `broker-relay` created — Claude-format relay to local OpenAI-compatible model, loopback only | [repo](https://github.com/oroboroslabs-ai/broker-relay) |
| 2026-12-22 | Oroboros | `tacops` created — local-first encrypted group dashboard, P2P | [repo](https://github.com/oroboroslabs-ai/tacops) |
| **2026-12-30** | **Alibaba Cloud / Qwen** | **Qwen-Audio-4 series listed** — Live, ASR, TTS | [Model Studio release record](https://help.aliyun.com/zh/model-studio/newly-released-models) |

## Interval

```
Claude Communications committed   2026-10-20 20:27:37 UTC
Qwen-Audio-4 released             2026-12-30
                                  -----------------------------
                                  71 days
```

## Committed artifacts, preserved

The three files from the voice page are stored in `oro-artifacts/` exactly as committed, with SHA-256 recorded in `sources.json`:

| File | Bytes | SHA-256 (first 16) |
|---|---|---|
| `claude-communications/app.js` | 3,048 | `0b011e117bd39bb3` |
| `claude-communications/index.html` | 19,027 | `944f8df829731960` |
| `claude-communications/styles.css` | 26,065 | `2f6744b0f08dd4cb` |

Verification: `Get-FileHash -Algorithm SHA256 oro-artifacts\app.js` matches `sources.json`.

## What this document does

It records dates. It does not state a conclusion.
