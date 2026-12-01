---
title: "Tesla V100 SXM2 16GB"
date: 2026-12-01
description: "The $250 road: how a Tesla V100 SXM2 travelled from AliExpress into a Windows machine — BIOS, three driver states, a siren, cardboard and Noctua, and a 150 W limit."
tags: ["v100", "rtx-3050", "windows"]
---

I ordered a Tesla V100 SXM2 16GB from AliExpress for $250. The plan was simple: plug it into the bench next to the RTX 3050, get 16 GB of VRAM instead of 6, and live happily. The plan did not survive contact with reality. Here is the road.

## The bench

| Component | What it is | Comment |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads | Cheap cores, four memory channels |
| Board | MSI X99A MPOWER | One full x16 — for the V100 |
| RAM | 128 GB DDR4 (120 usable) | 8×16; one channel is not fully working |
| GPU | RTX 3050 6 GB | Drives the display |
| OS | Windows 10 Pro 22H2 | That is how it happened |

The V100 has no video output at all. In Windows it can only run in TCC mode: it computes but does not drive a display. The monitor needs a second card — hence the 3050. This is not SLI and not “two cards for speed”; one of them simply has no ports.

The card sits in PCIe Gen3 x8, which is the limit of the SXM2-to-PCIe adapter. For a single card it does not matter much: during generation it is memory-bound, not bus-bound.

## BIOS

I plugged it in, powered on — the board did not see the card. The first obstacle was in the BIOS: a server card needs Above 4G Decoding and CSM disabled. I enabled it — the card appeared in the system. Then the main part began.

## First, make sure the card is alive

The “3050 + V100” pair did not get along under Windows right away, so I tested the purchase with a portable Linux on a USB stick: it sees both cards out of the box. I ran memory integrity tests — buying this kind of hardware is always a lottery. The memory is clean, ECC: 0 errors, the card is alive.

## Windows: three states of the machine

Under Windows the machine lived in three states:

1. **The 3050 works, the V100 does not.** The driver sees only the GeForce and ignores Volta.
2. **The V100 works, the 3050 does not.** The monitor is dead; AnyDesk and SSH save the day.
3. **“Both work.”** On some drivers it seemed to work — until the first reboot. Then a black screen, and AnyDesk and SSH again.

During that time AnyDesk and SSH became the eyes of the machine: you can only roll back a driver if you still have access to the system.

The driver matrix turned out to be narrow:

- **617.14** — was installed for the 3050 before the V100. It does not support Volta; forget it.
- **573.96 / 582.78** — support MCDM for the V100, but their INF has no RTX 3050 (`DEV_2584`). Install one and you are left without a display driver.
- **571.96** — sees both cards, but it is old, and some engines failed on it.
- **576.57** from CUDA 12.9.1 — current. The strata engine also required it.

There are two working versions, as you can see. I am on 576.57; the old `oem7.inf` is left in the system — a rollback path never hurts. The practical rule: do not chase the newest driver, check that its INF contains both Volta and the RTX 3050.

A separate chapter is WSL2: it requires MCDM, while the V100 in this configuration lives in TCC. Mutually exclusive: WSL2 is not available on this machine.

## First smoke test

The first model on the card was an old Gemma 12B — not because it is good, but to make sure the card is visible, the driver holds, the software computes, and nothing crashes. That is enough for a first run.

Then Qwen3-14B Q6_K at 48k context: prefill ~1,400 tok/s, generation ~51 tok/s, while the card draws ~50 W. The main point is already visible here: a dense model is memory-bound, not watt-bound.

Later I spread a 27B across both cards (`-ts 0.88/0.12`, 192k context): ~29 tok/s — 42% slower than a single V100, but with six times the context. The 3050 adds memory, not speed.

## The siren

Once the card started computing, it turned out that the stock V100 blower is not a cooler but a siren. It was impossible to stay in the same room with it. I pulled the card for a couple of days: the noise outweighed the benefit.

I brought it back with the “ECOCH” — an ecologically clean cooling cover. It is a cardboard shroud that directs airflow from a 140 mm case Noctua straight into the V100 heatsink. It looks like a backyard hack and works better than it sounds.

The shroud has a small surrounding setup:

- **Fan curve**: 42 °C → 40%, 54 °C → 70%, 66 °C → 100%.
- **Guard**: at 75 °C it kills the engine; at 80 °C, two readings in a row trigger a Windows shutdown.
- **Clock curve**: up to 65 °C the cap is 1,530 MHz; above that, 1,000 MHz.
- A separate surprise was Windows Task Scheduler: the fan curve and guard tasks were once terminated by “someone” with code `0x41306`, and the fan stuck at 40% at 65 °C. I restarted the tasks with `ExecutionTimeLimit=0` — they are alive.

{{< figure src="/img/v100-cardboard.svg" caption="Airflow diagram: the cardboard shroud directs air from a 140 mm Noctua into the V100 heatsink." >}}

## 150 W

By default the V100 wakes up with a 300 W limit, and the limit resets on every boot. So a task called “V100 power limit 150W” lives in the scheduler: 30 seconds after boot, with retries, it runs:

```bat
nvidia-smi -i 0000:02:00.0 -pl 150
```

Why 150 and not 300: during generation the card draws ~50 W — it is memory-bound. 150 W is headroom for prefill, where there is more computation. At idle: ~300 MHz, ~25 W, ~43 °C.

## The result

The card currently runs **Qwen3.8-Flash-Next IQ3_S (GSQ-RCO)** on the strata engine. The model weighs ~84 GB: experts are pinned in RAM; the shared trunk and hot experts live on the card. Context goes as high as needed: currently 512K via YaRN.

- Prefill: 700–1,300 tok/s.
- Decode: 50–60 tok/s.
- Temperatures: in agent tasks, ~65 °C on both chip and memory; they did not rise above 70–80 °C under load.

The janky rig that recently existed in three states and screamed with its blower now quietly computes half a million tokens of context.

## Configs and commands

```bat
nvidia-smi --query-gpu=index,name,temperature.gpu,temperature.memory,power.draw,clocks.sm,utilization.gpu --format=csv
nvidia-smi -q -d POWER
schtasks /Query /TN "V100 power limit 150W"
```

Tasks that must survive in the scheduler: `V100 power limit 150W`, `Fan curve V100`, `V100 guard`, `V100 clock curve`.

## What next

- Finish native Linux and look at vLLM: a V100 without driver roulette. The first attempt with Ubuntu booted as far as GRUB and never reached the network — the saga is paused.
- Compare 150 and 200 W on long prefills: where the limit actually starts to hurt.
- A separate piece: how the 3050 works as memory expansion and why it is not a “poor man’s SLI.”

If you have a similar janky rig, write how you dealt with the drivers. It seems everyone who has put a Tesla into a home machine has a story.
