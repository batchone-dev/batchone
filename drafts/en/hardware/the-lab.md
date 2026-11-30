---
title: "The lab"
date: 2026-11-24
description: "X99, a 20-core Xeon, 120 GB of DDR4, and an RTX 3050. Not a benchmark farm — just the machine I have."
tags: ["hardware"]
---

The lab is a used X99 workstation that was cheap for a reason.

## The parts that matter

| Part | What it is | Why it is here |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads, 2.2 GHz base | Cheap cores and lots of memory channels |
| RAM | 120 GB DDR4 | Enough to hold model weights that do not fit on the GPU |
| GPU | RTX 3050 | The smallest useful GPU I had on hand |
| Storage | NVMe for models, HDD for everything else | Loading a 20 GB file from a spinning disk is a special kind of pain |
| OS | Windows 10 | The software I use most has solid Windows builds |

The GPU has less VRAM than I would like. That is the central constraint of almost every experiment on this site: the model has to be split between a small, fast memory and a large, slow one.

## What this machine is for

- Running 30B-class mixture-of-experts models with partial offload.
- Comparing quantizations on the same prompt and the same build.
- Measuring the real cost of context: RAM, VRAM, and tokens per second.
- Finding the point where more CPU threads stop helping.

## What it is not

A benchmark farm. There is one GPU, one CPU, and one person who has to keep the thing running. Results will be useful to people with similar hardware, not to anyone choosing between data-center accelerators.

## Power and noise

The machine is not free to run. I will write down electricity measurements when I have a reliable meter, rather than guessing from the power supply rating. Noise is manageable, but it is not a laptop.
