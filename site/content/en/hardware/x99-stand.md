---
title: "The bench: a 2016 X99 box, 128 GB of DDR4 (120 usable) and a V100 on an adapter"
date: 2026-12-01
description: "What the machine that runs the models is made of: an old Xeon, cheap DDR4, two GPUs and Windows 10."
tags: ["x99", "v100", "ddr4"]
---

This machine was built in 2016 for 3D work and has been upgraded a few times since, but only one change was made for neural networks: the V100. Everything else was already there — twenty Xeon cores, four memory channels and 128 GB of DDR4 that looked excessive in 2016 and turned out to be the main resource now.

## What is inside

| Component | What it is | Why it is here |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads, 2.2 GHz base | Cores for offload, four memory channels |
| Board | MSI X99A MPOWER | One full x16, occupied by the V100 |
| RAM | 128 GB DDR4, 8×16 | The system sees 120; one channel is incomplete |
| GPU 0 | RTX 3050 6 GB | Drives the display, barely used for inference |
| GPU 1 | Tesla V100 16 GB, SXM2 from AliExpress | All inference happens here |
| Disks | NVMe for models, HDD for everything else | Loading 20 GB from a spinning disk is its own kind of pain |
| OS | Windows 10 Pro 22H2 | I live on Windows until something like vLLM forces Linux |

Memory is the point of this build. Eight 16 GB sticks give 128 GB, but one channel is incomplete, so the system sees 120. I did not bother replacing the sticks: 8 GB changes nothing, because working models are usually under 100 GB. The page file is disabled so the machine does not spend ages swapping; if a model does not fit, I would rather find out immediately.

Memory speed matters more than capacity here. Four channels of DDR4 are slow next to the HBM2 on the card itself, so a dense model that did not fit in VRAM runs several times slower, while a MoE with expert offload survives because each token reads only part of the weights.

## Why two GPUs

The V100 has no display output at all, and under Windows it can only run in TCC mode: it computes and shows nothing. So the monitor stayed on the 3050, which also lends its 6 GB to the tensor split when a model does not fit in 16.

The card sits at PCIe Gen3 x8 because the SXM2-to-PCIe adapter does not do more. For a single card that does not matter: generation is bound by memory, not by the bus. With two cards the bus starts to matter, but that deserves its own post with measurements.

## What it cannot do

There is no native Linux on it. The first attempt with Ubuntu got to GRUB, never reached the network, and I have not gone back. As a result, vLLM and everything that needs Linux is out of reach: what remains is llama.cpp and custom Windows engines.

It also cannot be quiet, because the stock V100 blower howls badly enough that you cannot stay in the room; a cardboard shroud and a 140 mm Noctua replaced it, and that is a separate post.

Power comes from nvidia-smi: there are numbers for the card, none for the whole machine, and I have not installed a wattmeter. So "how much electricity" is still an estimate.

## What it is used for

- Large MoE models with expert offload to CPU.
- Dense models with a small context, when predictable speed matters.
- Comparing quantizations on the same prompt and the same build.
- The price of context: how much RAM, VRAM and tok/s each step from 32k to 512k costs.
- The point where adding CPU threads stops helping.

Next I want to plot the price of context on one model: 32k, 128k and 512k, measuring RAM, VRAM and tok/s at each step. That answers the question of where memory ends and patience begins.
