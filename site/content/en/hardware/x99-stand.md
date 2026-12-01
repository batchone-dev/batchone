---
title: "The bench"
date: 2026-12-01
description: "X99, Xeon E5-2698 v4, 128 GB DDR4 (120 usable), and a Tesla V100 16 GB."
tags: ["x99", "v100", "ddr4"]
---

This is not a server or an “AI workstation” — just a work machine built from used parts. Here is what is in it and why.

## What matters

| Component | What it is | Why it is here |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads, 2.2 GHz base | Cores for offload and four memory channels |
| RAM | 128 GB DDR4 (8×16; 120 usable) | Weights that do not fit in VRAM |
| GPU 0 | RTX 3050 | Display output; not used for inference |
| GPU 1 | Tesla V100 16 GB (SXM2 from AliExpress, adapter with a blower) | All inference happens here |
| OS | Windows 10 | I live on Windows until I need engines like vLLM |

Eight 16 GB sticks, but one memory channel is not fully working, so the system sees 120 GB. It does not affect the tests: the models I run are usually under 100 GB, and without a page file, going bigger is risky.

## What it is for

- Running large MoE models with CPU offload.
- Running dense models with a small context.
- Comparing quantizations on the same prompt and the same build.
- Measuring the real cost of context and the point where adding CPU threads stops helping.
- Testing custom inference engines.

## The main job

Stable inference of large models on custom engines — solving real tasks cheaply. The results apply to builds from the same kind of used hardware, not to choosing data-center accelerators.
