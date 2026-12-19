---
title: "NemoChonk 95B on V100: all prompts finished, quality in question"
date: 2026-12-19
description: "NemoChonk-Nano-95B-A7B-Preview in UD-Q4_K_XL on X99: P1–P5 completed, but visuals and physics are clearly weak. Quant, llama.cpp build or the model itself — still unclear."
tags: ["showcase", "nemochonk", "v100", "local-llm"]
draft: true
---

We ran NemoChonk-Nano-95B-A7B-Preview through the same five Showcase prompts (P1–P5). It ran on the X99: Xeon E5-2698 v4, V100 16 GB, 120 GB DDR4, llama.cpp b13171-mix-8dc11a8 from 18.12.2026, UD-Q4_K_XL, vision, 512k context, no MTP. The experts stayed on the CPU, so the V100 was only 30–40% utilized and decode crawled at 25–30 tok/s. Each prompt took about an hour — the same as earlier local models, despite the much lower speed.

All five prompts finished, but the output is weak. P1 Fluid Ink breaks visually after a couple of seconds; P2 The Last Lighthouse has placement mistakes; P3 Alchemy Sandbox lets sand refuse to sink through water, with water feeling too dense and objects getting stuck. P4 and P5 passed their formal checks, but they still do not look like the work of a 95B model.

What is actually hurting quality — the quant, the build/engine, or the model itself — is not clear yet. UD-Q4_K_XL is an aggressive dynamic quant, while the original model was trained in MXFP4; the Q8 file is reportedly only about 8 GB larger than Q4. The llama.cpp V100 build, expert offload, chat template and temperature are also suspects. This is not a verdict on the model: we are putting NemoChonk aside until V100 support improves and we can compare Q8 or another quant.
