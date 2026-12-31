# qwen-new-audio — evidence set

Built 2026-12-31. Everything here is verifiable by a third party without trusting this file.

## Contents

| Path | What it is |
|---|---|
| `TIMELINE.md` | Dated sequence, every entry with a source URL |
| `EXHIBIT.md` | Capability comparison, dates only, no conclusion |
| `dates.csv` | Machine-readable dates |
| `sources.json` | Commit SHA, artifact hashes, repo metadata, Qwen sources |
| `oro-artifacts/` | The voice page exactly as committed — `app.js`, `index.html`, `styles.css` |
| `qwen-release/announcement.txt` | The Qwen-Audio-4 announcement text with date and links |
| `SHA256SUMS.txt` | Integrity for every file in this folder |

## The two dates

```
Claude Communications committed   2026-10-20 20:27:37 UTC   commit fce08892d147
Qwen-Audio-4 released             2026-12-30
                                  71 days
```

## How to verify

**The Oroboros date** — open the commit:
https://github.com/oroboroslabs-ai/anthropic/commit/fce08892d147
GitHub records the author date and the exact tree. The file contents in `oro-artifacts/`
are byte-identical to that commit.

**The artifact hashes** — recompute and compare to `sources.json`:
```powershell
Get-FileHash -Algorithm SHA256 .\oro-artifacts\app.js
```

**The Qwen date** — Alibaba Cloud Model Studio release record lists Qwen-Audio-4 as
added 30 December 2026:
https://help.aliyun.com/zh/model-studio/newly-released-models

**This folder's integrity:**
```powershell
Get-Content .\SHA256SUMS.txt | ForEach-Object {
  $h,$f = $_ -split '  ',2
  if ((Get-FileHash -Algorithm SHA256 $f).Hash.ToLower() -eq $h) { "OK   $f" } else { "FAIL $f" }
}
```

## What this set does not contain

No claim of derivation. No comparison of internals. No suggestion about how either
system was built. It records what exists, when it existed, and what it does.

The dates and the capability tables are in the same folder. That is the whole document.
