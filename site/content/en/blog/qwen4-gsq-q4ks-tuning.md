---
title: "Qwen4 GSQ-RCO Q4_K_S on V100: tuning Strata for speed"
date: 2026-12-20
description: "Decode and prefill measurements for Qwen4-35B-A3B GSQ-RCO Q4_K_S on V100: lowering --kv-resident to 20480 is the main win, prefill scales to 16K."
tags: ["qwen4", "gsq-rco", "v100", "strata", "local-llm"]
draft: false
---

The model is Qwen4-35B-A3B in GSQ-RCO Q4_K_S (ISTA-DASLab), 19.49 GiB, plus a 38.15 GiB BF16 ngram file. The engine is `strata.exe` perf5 for V100 (control — Strata 0.2.35); the config is `qwen4_gsq_q4ks_1m_vision_mtp.json`.

## Decode

Measured on an agent-style mix of prose and code (“write any code of about 200 lines”), reasoning off, starting at ≤55 °C, 12 runs per configuration.

| Config | Expert slots in VRAM | Mean decode | Min / Max | Gain |
|---|---:|---:|---:|---:|
| resident 256K, reserve 512 | 4499 | **150.8 tok/s** | 137.6 / 177.6 | baseline |
| resident 20K, reserve 512 | 6049 | **178.3 tok/s** | 171.3 / 185.2 | **+18.2%** |
| resident 20K, reserve 256 | 6211 | **178.4 tok/s** | 167.4 / 186.3 | +0.1% (noise) |

The main win is lowering `--kv-resident` from 262144 to 20480: it frees VRAM for 1550 more expert slots and adds 27.4 tok/s (+18.2%) to decode. Lowering `--vram-reserve-mib` from 512 to 256 gives +162 slots (+2.7%) but does not change speed — we keep 256 only as a small margin.

For comparison, our P1–P5 run before tuning (1M context, `--kv-resident 262144`, `--prefill 4096`) shows in the log: **peak prefill ~1478 tok/s** (typically around 1300–1480 tok/s on long prompts), **mean decode 121.6 tok/s**, min 95.7, max 196.1, about 310 requests. Averages over short prompts and replies are low here, so peaks and long segments are the useful comparison. Moving to 20K resident is about **+46%** over that 122 tok/s level. A separate 16K context + resident 16384 test showed 160.2 tok/s over 5 requests, but it cannot be compared directly with the 1M configurations.

## Prefill

| `--prefill` | Measured | Log (partial 255,948-token run, cancelled) |
|---:|---|---:|
| 4096 | 1700–1800 tok/s | 1592.5 tok/s (178,772 tokens / 112.3 s) |
| 8192 | 2400–2600 tok/s | 2333.3 tok/s (103,987 / 44.6 s) |
| 16384 | 2800–3200 tok/s | 2650.1 tok/s (175,967 / 66.4 s) |

8K vs 4K is roughly +35–40% prefill; 16K vs 8K is another ~+20%. But at 16K the chip climbs above 72 °C and the clock curve starts cutting the ceiling, so 16K is kept as a compromise. `--prefill` does not change the number of expert slots: at 8K and 16K it is the same 6211 slots.

## What changed

- `--kv-resident`: 262144 → **20480** — the main source of decode speedup.
- `--vram-reserve-mib`: 512 → **256** — +162 slots, speed within noise.
- `--prefill`: 4096 → 8192 → **16384** — prefill 1700–1800 → 2400–2600 → 2800–3200 tok/s; 16K already runs above 72 °C.
- V100 PL: 150 W → 200 W → **180 W** — raising power improved speed, but 180 W was chosen as the temperature compromise.
- Clock curve: throttling thresholds moved to 69–75 °C; Guard: kill 78 °C / shutdown 80 °C; Fan: 40% up to 40 °C, 70% at 50 °C, 100% from 60 °C.
- `--max-context 1048576`, `--kv int8`, `--spec 4 --spec-min-p 0.5`, `--expert-cache auto`, `--ple-io ram` were unchanged. MTP acceptance in the measurements was around 70–80%. Vision stays on CPU: `mmproj-F16`, `max_tokens 2048`.

## What did not work

- **Removing `--kv-resident` entirely is not an option:** the engine tries to keep the whole 1M resident and fails at load (`LastTaskResult=1`). The minimum for 1M is 20480 (per QWEN4_35B.md).
- `--kv-resident 32768` works, but 20480 is faster and recommended by the documentation.
- `--vram-reserve-mib` below 256 was not tested: 256 already gives only +2.7% slots and zero speed, so the OOM/scratch/vision risk is not justified.
- PL 200 W is faster but hotter; prefill 16K is the maximum for the current cooling.

## Current config

```text
--max-context 1048576
--kv int8
--kv-resident 20480
--vram-reserve-mib 256
--prefill 16384
--spec 4 --spec-min-p 0.5
--expert-cache auto
--ple-io ram
MTP: mtp-rt-blk40 (from blk.40 Q4_K_S)
Vision: CPU, max_tokens 2048
PL: 180 W
Clock: <=69 → 1530; 69–75 → 1530→1000; >=75 → 1000
Guard: kill 78 °C / shutdown 80 °C
```
