---
title: "Tests on Xeon E5-2698 v4, 120 GB DDR4, Tesla V100 16 GB"
date: 2026-12-02
description: "Measured prefill and decode on a V100: code and prose, with Qwen running inside a full 512K YaRN window."
tags: ["test", "qwen", "qwen4", "qwen27b", "qwen35", "bonsai", "gemma4", "spark", "lfm3", "strata", "v100"]
draft: false
---

| Model / quant | Engine / version | Context | Prefill avg | Decode code avg | Decode prose avg | Parameters |
|---|---|---:|---:|---:|---:|---|
|  |  |  |  |  |  |  |
| Qwen Flash Next IQ3_S | Strata 0.2.23 / engine 0.1.69 | 32,768 | 861.7 | 73.9 | 39.4 |  |
|  |  | 65,536 | 861.1 | 79.3 | 39.0 |  |
|  |  | 131,072 | 840.0 | 65.5 | 38.2 |  |
|  |  | 262,144 | 806.2 | 64.2 | 37.1 |  |
|  |  |  |  |  |  |  |
| Qwen3.8-27B IQ3_S | llama.cpp b12900 | 32,768 | 259.4 | 43.7 | 27.8 | `KV q8_0` |
|  |  | 63,680 | 162.2 | 36.2 | 24.3 | `KV q8_0` |
|  |  |  |  |  |  |  |
| Qwen4 35B-A3B Q4_K_XL | Strata 0.1.73 / PR 7774 | 32,768 | 1363.0 | 103.5 | 66.2 | `MTP 4` |
|  |  | 65,536 | 1372.6 | 103.3 | 70.7 | `MTP 4` |
|  |  | 131,072 | 1381.7 | 97.0 | 68.4 | `MTP 4` |
|  |  | 260,288 | 1382.1 | 102.3 | 62.3 | `MTP 4` |
|  |  |  |  |  |  |  |
| Qwen3.6 35B-A3B Q4_K_XL | llama.cpp b12900 | 32,768 | 221.4 | 80.1 | 67.7 | `-cmoe CPU, cache 4096` |
|  |  | 63,680 | 193.0 | 73.9 | 59.6 | `-cmoe CPU, cache 4096` |
|  |  |  |  |  |  |  |
| Bonsai 2.5 27B Q2_0 | PrismML b12128 | 32,768 | 467.4 | 55.7 | 36.2 | `KV q8_0` |
|  |  | 65,536 | 339.1 | 43.2 | 28.1 | `KV q8_0` |
|  |  | 129,216 | 231.5 | 31.0 | 18.7 | `KV q8_0` |
|  |  |  |  |  |  |  |
| Gemma 26B A4B Q3_K_M | llama.cpp b12900 | 32,768 | 450.5 | 65.5 | 39.3 | `KV q8_0` |
|  |  | 65,536 | 254.7 | 41.4 | 26.5 | `KV q8_0` |
|  |  | 129,216 | 137.7 | 26.1 | 16.1 | `KV q8_0` |
|  |  |  |  |  |  |  |
| Spark X2.6 4B Q4_K_M | llama.cpp b12900 | 30,912 | 983.5 | 109.4 | 109.3 |  |
|  |  | 65,536 | 528.5 | 58.5 | 59.0 | `KV q8_0` |
|  |  | 131,072 | 291.5 | 40.6 | 40.5 | `KV q8_0` |
|  |  | 260,288 | 157.1 | 24.7 | 24.1 | `KV q8_0` |
|  |  |  |  |  |  |  |
| LFM3 1.7B Q8_0 | llama.cpp b12900 | 30,912 | 8476.9 | 175.3 | 175.1 |  |
|  |  | 65,536 | 6409.2 | 121.0 | 120.5 | `KV q8_0` |
|  |  | 131,072 | 4190.9 | 88.0 | 87.9 | `KV q8_0` |
|  |  | 260,288 | 2567.4 | 59.4 | 58.8 | `KV q8_0` |

**Standard.** Defaults of the engine and version named in the row. The Parameters column lists deviations only; I do not repeat `ctx` because it is in Context, and `KV f16` is the llama.cpp default, so it is not listed either. Bonsai runs on PrismML llama.cpp b12128 (CUDA 12.4).

**LFM3 and Spark, 32K.** A separate run with the default KV f16, two repeats and a 4K prefix warmup; actual depth 30,912. The first cold LFM3 sample (1,218 tok/s) is not used.

**LFM3 and Spark, 64–256K.** The model was served with `ctx 262144` and `KV q8_0`; without that, 262K does not fit. 64K and 128K — two repeats, 256K — one; actual depth 260,288.

**Qwen Flash Next (GSQ-RCO), Strata.** The model ran with a full **524,288-token** context expanded through **YaRN**; every measurement was made inside that window. The table shows 32–262K slices, not an extrapolation: these are speeds on the real 512K window the agent uses. Strata 0.2.23, control 0.1.70, **engine 0.1.69**, `PLE io=ram`. The engine version matters: 0.1.67 was about 50% faster at prefill but slower at decode, so numbers from different versions are not comparable. The key setting is `STRATA_ROUTE_TAIL_SKIP=0`, the default; some raise it for speed at the cost of quality. Prefill and prose — one repeat per depth; the actual depths at 32K, 64K, 128K and 262K were 32,768, 65,536, 131,072 and 262,144.

**Qwen3.8-27B, llama.cpp.** Only 64K for now: 96K did not fit in VRAM. One repeat, `KV q8_0`, MTP `n-max 3`, no vision. I did not push the profile past 64K. This is an older architecture; Flash Next has a different KV design and YaRN, so 64K versus 512K is not just a difference in model class, and the two cannot be compared on context length alone.

**Qwen4-35B-A3B, Strata.** Strata 0.1.73 / PR 7774. In this build `q4_lite`, `KV int8` and engram `--ple-io ram` are the only options, not settings we chose. The Parameters column keeps only `MTP 4`: MTP is optional, and these runs used it. One run per depth; 260K came from a separate run because at 262K a 292,090-token prompt left no room for an answer. Prefill 1363–1382, code 97–103; numbers are not final.

**Qwen3.6-35B-A3B, MoE cache.** This is the fastest of the three configurations: Strata gave 30.6 code at 32K, llama.cpp with partial offload gave 16.0, and the MoE cache with `-cmoe experts CPU` and a 4,096 MiB cache gave 80.1. One run per depth; the spread between launches is large, so these are numbers for the best working profile. I did not push it past 64K.

**Bonsai 2.5 27B, PrismML.** PrismML llama.cpp b12128 (CUDA 12.4), `ctx 131072`, `KV q8_0`, MTP `n-max 3`; one repeat per depth. 131K was actually 129,216 — the model was not pushed higher.

**Gemma 4 26B-A4B.** One run per depth, `KV q8_0`; I did not test above 96K and the profile tops out at 131K. At 129,216 tokens it still produces 16.1 tok/s of prose.

**Qwen decode code.** A separate extended run: six repeats at targets of 30/62/126/254K, actual depths 29,312 / 61,073 / 124,577 / 252,540. The code numbers therefore differ slightly in depth from the prefill/prose run; what they show is an honest spread, not one lucky sample.

**How it is measured.** Prefill is prefix-only on a unique prefix, with no answer. Prose is a separate request from the same prefix with a cache prefix. Decode code for LFM3 and Spark uses the same method; for Qwen it comes from the separate six-repeat run. Bonsai — one repeat per depth. The table shows the average over valid runs. Tokens per second; context in tokens. An empty Parameters cell means the engine default.
