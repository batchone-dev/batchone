---
title: "Qwen3.8-Flash-Next on a V100: 512K context and 60 tok/s"
date: 2026-12-01
description: "An 83.6 GB MoE model on a 16 GB V100: Strata, experts in RAM, 512K context, 60 tok/s and long agent runs."
tags: ["qwen", "v100", "strata", "qwen4exp"]
---

I run Qwen3.8-Flash-Next IQ3_S on a 16 GB V100: 83.6 GB of weights, a 524,288-token context and 50–60 tok/s decode. The model does not fit in VRAM, and it is not supposed to: the experts live in RAM, while the shared trunk and the hot experts stay on the card. The result is a working tool for long agent tasks, not a one-prompt demo.

## What it is

Qwen3.8-Flash-Next is a sparse MoE. In IQ3_S it weighs about 83.6 GB, but not all of it runs for every token: some experts stay in system memory, and the V100 holds the shared trunk plus the experts that are needed most often. I keep the PLE table in RAM as well, because with 128 GB installed (the system sees 120) that is cheaper than reading it from disk.

The context is the other half of the story. 512K comes from YaRN, the KV cache is int8, and only 32K cells per layer stay resident in VRAM; the rest lives in pinned RAM. That is why 512K adds about 3.1 GiB of RAM rather than VRAM: the resident tail on the card stays the same as at 256K. On a 16 GB card that distinction is everything.

The model also has a 1.2 GB DFlash2 drafter and MTP; in my runs the draft acceptance was 77.2%. It is not free speed, but on a long answer it is noticeable.

## How it fits

The V100 sits at about 15.6 GB. The RTX 3050 does not take part: it drives the display. Eight 16 GB sticks give 128 GB, but one channel is incomplete, so the system sees 120; that is enough because the working models are usually under 100 GB.

The first load from the HDD took about 11 minutes. After that the API is at `http://192.168.0.23:8081/v1`, model `qwen3.8-flash-next-iq3_s`.

## Speed

I measured the same profile on Strata 0.1.64 and 0.1.67: 524,288 context, IQ3_S, a cold prefill on a 59,282-token prompt, and decode on 4,096 tokens of code.

| Mode | 0.1.64 | 0.1.67 |
|---|---:|---:|
| Prefill, ~59K | 1,237.0 tok/s | 811.9 tok/s |
| Decode | 51.2–55.7 / 53.9 tok/s | 57.2–62.0 / 60.1 tok/s |

0.1.67 lost about 34% of prefill and gained 11% of decode. The cause is not the core: on cards up to 16.5 GiB it holds the prompt chunk at 8,192 instead of 14,848, so a large prompt does not eat VRAM that the hot expert slots need. A larger chunk can be restored with `STRATA_NV_CHUNK`, at the cost of decode.

In a working session of 59 requests and 88,083 tokens, the average decode was 53.3 tok/s, the median 51.0 and the maximum 68.1. At 512K context prefill stays around 700–1,300 tok/s and decode at 50–60; I have not seen a cliff after which the model stops being usable.

## Long context

512K is not a number on a spec sheet. At 184K tokens I once hit a stall on 0.1.65: the engine sat for 61 seconds and the watchdog took it down, even though memory and ECC were clean. I did not see it repeat on 0.1.64 or 0.1.67; 0.1.64 survived more than 300 agent cycles with contexts up to 300K without a hang.

The current engine is 0.1.69 with the same flags as 0.1.67: `--context 524288`, `--kv int8`, `--mtp on`, `--vision cpu`, `--gpu 1`, `--set ple-io=ram`. I do not have a separate benchmark for 0.1.69; 0.1.67 stays as the fallback.

## What it has built

The model has done more than chat replies. It has carried projects where the important part is a long chain of tools and corrections, not a single prompt.

- **A massing model of a city block for Revit.** Geodata is collected from an address through OSM/Overpass, about twenty layers are assembled in QGIS, and the result goes to IFC and DXF for Revit. The model drove the pipeline, worked through coordinate errors and kept the context between steps.
- **A personal VPN.** Not a public service, but a tunnel on **VLESS + Reality + XHTTP** over Xray on a foreign VPS. The model helped with configuration and diagnosis.
- **A few small games.** Built for fun, with no product goal.
- **An agent harness for local inference.** Long sessions, tool calls, file reads and context control; the point is that the model does not fall apart on the tenth step.

This is not proof that it is the best model. It is an example of a workload where ordinary 8K models start losing the thread.

## Launch

The current run is Strata 0.1.69, V100, 512K:

```bat
strata.cmd launch ^
  --model-path "H:\_agent\share\Qwen3.8-Flash-Next-GSQ-RCO\IQ3_S" ^
  --model iq3_s --context 524288 --kv int8 --mtp on ^
  --vision cpu --gpu 1 --set ple-io=ram ^
  --access local --port 8080 --no-tui --yes
```

`--gpu 1` is the V100, `--vision cpu` leaves vision on the CPU, and `--set ple-io=ram` moves the PLE into memory. `STRATA_ROUTE_TAIL_SKIP=0` is set explicitly: the current engine does not need the non-standard tail skip.

## Current state

Qwen3.8-Flash-Next is now the main tool for long tasks on this machine: 512K context, 50–60 tok/s, agent chains over hundreds of thousands of tokens. The next step is to test 0.1.69 on long sessions and find where the context headroom actually ends.
