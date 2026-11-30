---
title: "Why I run models on a 2016 Xeon"
date: 2026-11-30
description: "A used X99 board, 120 GB of DDR4, and one small GPU. This is the hardware I have, and these are the questions I want to answer with it."
tags: ["local-llm", "hardware"]
---

The first time I tried to run a 7B model locally, I did what everyone does: downloaded the most popular file, opened a chat window, and watched my computer turn into a space heater. It worked, technically. It was also slow enough that I stopped using it.

That was the point where the interesting questions started. Not "which model is best" — that changes every few weeks — but "what actually fits on this machine, and what does it cost in time and electricity?"

## The machine I have

The lab machine is a used X99 platform: a Xeon E5-2698 v4 with 20 cores and 40 threads, 120 GB of DDR4, and an RTX 3050. The GPU is the smallest part of the system. Most of the memory is slow, cheap, and abundant, which turns out to be a useful shape for running mixture-of-experts models.

This is not a flex. It is the hardware I ended up with after years of buying retired server parts instead of new consumer ones. It is also much closer to what most people have than a benchmark rig with four GPUs.

## What this site is

A lab notebook. I write down:

- **Tests** — what I measured, on which build, with which flags, and what I think the numbers mean.
- **Guides** — the steps that worked, including the ones that wasted an evening.
- **Hardware** — what is in the machine, what it costs to run, and where it runs out of headroom.
- **Blog** — notes, ideas, and things I am still figuring out.

I am not interested in publishing news. A model release is only interesting to me when I can run it, measure it, and compare it with the previous one on the same machine.

## What I want to answer

Can a 2016 server platform with one modest GPU run the models people actually want to use in 2026? How much of a 30B-class mixture-of-experts model can live on the GPU before the CPU becomes the bottleneck? When does quantization stop being a free lunch? And how much electricity does this hobby really consume?

I do not know the answers yet. That is the point.

If you are here for headlines, this is the wrong place. If you want to know what happens when you give `llama.cpp` 120 GB of DDR4 and a GPU from the bottom of the stack, welcome.
