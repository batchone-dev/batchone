---
title: "NemoChonk and Muse-Glimmer on V100: two runs, one problem"
date: 2026-12-19
description: "NemoChonk 95B and Muse-Glimmer 30B on the local stack: P1–P5 finished, but both quality results are weak. Quant, engine or the models themselves — still unclear."
tags: ["showcase", "nemochonk", "glimmer", "v100", "local-llm"]
draft: false
---

We ran two very different local models through Showcase P1–P5 — NemoChonk-Nano-95B-A7B-Preview (MoE, 95B total / 7B active) and Muse-Glimmer-1.5-30B (dense, 30B). Both ran on the X99 with a V100 16 GB and llama.cpp b13171-mix-8dc11a8 from 18.12.2026, both in UD-Q4_K_XL, with vision and without MTP. Both decoded at roughly 25–30 tok/s, and each prompt took about an hour.

NemoChonk ran with a 512k context and reasoning `max`: P1 Fluid Ink broke visually after a couple of seconds; P2 The Last Lighthouse had placement mistakes; P3 Alchemy Sandbox let sand refuse to sink through water, with water feeling too dense and objects getting stuck. P4 and P5 passed their formal checks, but still did not look like the work of a 95B model.

Muse-Glimmer ran with a 400k context, reasoning `xhigh` (the official maximum) and two GPUs; dflash no longer fit. The result was the same: P1 barely works; P2 has many problems — animation is too fast, geometry falls apart, some objects are missing; P3 works partially, but material interactions are strange; P4 Orbital Garden nominally works but is ugly; P5 Clockwork Orrery has a broken cutaway control and part of the mechanism is broken.

What is actually hurting quality — the quant, the build/engine, chat template, sampling, offload, or the models themselves — is not clear yet. The symptoms are too similar across two different architectures: P4 still holds, while P1–P3 and P5 fall apart. This is not a verdict on either NemoChonk or Muse-Glimmer: both are on hold until V100 support improves and we can compare other quants and engines.
