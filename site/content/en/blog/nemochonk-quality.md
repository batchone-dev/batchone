---
title: "NemoChonk, NemoChonk Ultra and Muse-Glimmer on V100: three runs"
date: 2026-12-24
description: "NemoChonk UD-Q4_K_XL, NemoChonk Nano Ultra and Muse-Glimmer 30B on the local stack: P1–P5, quality, and questions about quant/engine."
tags: ["showcase", "nemochonk", "nemochonk-ultra", "glimmer", "v100", "local-llm"]
draft: false
---

We ran three local configurations through Showcase P1–P5: NemoChonk-Nano-95B-A7B-Preview in UD-Q4_K_XL (MoE, 95B total / 7B active), NemoChonk Nano Ultra — Strata's ultra quant on a newer engine, and Muse-Glimmer-1.5-30B (dense, 30B).

**NemoChonk Nano UD-Q4_K_XL** ran through llama.cpp b13171-mix-8dc11a8 on a V100 16 GB, with a 512k context and reasoning `max`. The result was weak: P1 Fluid Ink broke visually after a couple of seconds; P2 The Last Lighthouse had placement mistakes; P3 Alchemy Sandbox let sand refuse to sink through water, with water feeling too dense and objects getting stuck. P4 and P5 passed their formal checks, but still did not look like the work of a 95B model.

**NemoChonk Nano Ultra** is not UD-Q4_K_XL but Strata's ultra quant. It was run on a heavily improved engine, with a 524k context, `reasoning=max` and native vision. The result is noticeably better: the model no longer breaks the scenes that failed before and looks usable overall, although some scenes are still not ideal.

**Muse-Glimmer-1.5-30B** ran with a 400k context, reasoning `xhigh` (the official maximum) and two GPUs; dflash no longer fit. The result was the same: P1 barely works; P2 has many problems — animation is too fast, geometry falls apart, some objects are missing; P3 works partially, but material interactions are strange; P4 nominally works but is ugly; P5 has a broken cutaway control and part of the mechanism is broken.

What is actually hurting quality — the quant, the build/engine, chat template, sampling, offload, or the models themselves — is still unclear. NemoChonk Ultra shows that the unfinished engine could have been a significant part of the problem; but Muse-Glimmer and UD-Q4_K_XL still produce symptoms that are too similar to call it final.
