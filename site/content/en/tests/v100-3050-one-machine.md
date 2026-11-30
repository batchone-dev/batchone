---
title: "A V100 and a 3050 in one box: drivers, cardboard, and 150 W"
date: 2026-11-30
description: "How I got a Tesla V100 SXM2 and an RTX 3050 working in one Windows machine: driver matrix, a cardboard shroud with a Noctua fan, a 150 W cap, guards, and the first Gemma 12B tests."
tags: ["v100", "rtx-3050", "windows", "cooling"]
---

I have a Tesla V100-SXM2-16GB and an RTX 3050 6 GB living in the same machine. The first one has no display output at all; the second one drives the monitor. Between them: a Xeon E5-2698 v4, 120 GB of DDR4, and a Windows 10 install that was never designed for this zoo.

This is not a server and not an "AI workstation". It is a scrap rig built from what I had, and it still demands a ritual every now and then. Here is what worked, what broke, and what numbers I have so far.

## What works

- The V100 runs as a compute card in TCC; the 3050 drives the display and occasionally takes some layers.
- Both are visible under driver **576.57**; the old 571.96 package is kept for rollback.
- The V100 is capped at **150 W**: by default it wakes up at 300 W after every reboot.
- The stock turbine was replaced with a cardboard shroud and a 140 mm Noctua fan. This is not a joke; it is the cooling system.
- There is a temperature guard, a clock curve, and a fan curve.
- The first tests were an old **Gemma 12B**, then Qwen3-14B Q6_K: **51 tok/s** generation at 150 W.

## The hardware

| Part | What it is | Note |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads | Old, cheap, plenty of PCIe lanes |
| Board | MSI X99A MPOWER | 8 DDR4 slots, one x16 for the V100 |
| RAM | 120 GB DDR4 | 7×16 + 1×8 GB; the last stick is suspicious but works |
| GPU 0 | Tesla V100-SXM2-16GB | compute, TCC, no display output |
| GPU 1 | RTX 3050 6 GB | display, occasionally a second card for offload |
| OS | Windows 10 Pro 22H2 | because that is how it happened |
| Driver | NVIDIA 576.57 | both cards at once |

The V100 runs at PCIe Gen3 x8 even though it supports x16. For a single card this is not the main issue: during generation it is limited by HBM bandwidth, not the bus.

## Why two cards

The V100-SXM2 is a server card with no display engine. Under Windows it only works in TCC (Tesla Compute Cluster): it computes, but it cannot drive a monitor. The monitor needs a second card, hence the RTX 3050.

This is not SLI and not "two cards for speed". In the normal case the model lives entirely on the V100 and the 3050 just draws the desktop. The second card becomes useful when you need more context: you can spread layers across both cards, but that is a separate story.

## Drivers: 617.14 and other adventures

The biggest pain was not the hardware. It was the drivers.

- **617.14** is the old GeForce driver that was installed for the 3050. It does not support Volta. If you need the V100, forget it and do not go back.
- **571.96** worked with both cards, but it is old.
- **576.57** (32.0.15.7657) from CUDA 12.9.1 is the working pair for the V100 and the 3050. The old `oem7.inf` package is left in the system as a rollback path.
- **573.96 / 582.78** support MCDM for the V100, but their INF has no RTX 3050 (`DEV_2584`). Installing them leaves the display card without a proper driver.

Then comes WSL2. It requires MCDM. The V100 under Windows runs in TCC, and switching `nvidia-smi -dm 2` on 576.57 or 571.96 makes the card disappear after a reboot. Restoring it requires `pnputil /add-driver` with the INF. In other words, WSL2 and the V100 are mutually exclusive in this configuration.

I tried native Linux: installed Ubuntu 24.04 on the spare 23 GB of the SSD without touching Windows. GRUB appears, but the system never reaches the network or SSH. That is a separate adventure, currently paused. So I work under Windows.

The practical rule: do not chase the newest driver. First check that it contains both Volta and the RTX 3050, and keep the old INF around.

## Cooling: turbine, cardboard, and Noctua

The stock V100 turbine is not a cooler, it is a siren. On the test bench it screamed loudly enough that being in the same room was unpleasant. I even removed the card for a couple of days because the noise outweighed the usefulness.

I put it back with the **ECCC** — an ecologically clean cooling cover. It is a cardboard shroud that directs a 140 mm Noctua case fan straight into the V100 heatsink. It looks like a bad idea and works better than it sounds.

What else is in place:

- **Fan curve**: 42 °C → 40%, 54 °C → 70%, 66 °C → 100%; the fan is connected to Fan #4 / sysfan2.
- **V100 guard**: at 75 °C it kills `llama-server`, `strata.exe`, and `strata-vision.exe`; at 80 °C, two consecutive readings trigger a Windows shutdown.
- **Clock curve**: up to 65 °C the ceiling is 1530 MHz; at 69 °C it drops to 1000 MHz and stays there above that; minimum 300 MHz. When the card cools down, the ceiling rises by 40 MHz per cycle so it does not oscillate.
- **Monitoring**: core and HBM temperatures separately, watts, clocks, and the configured power limit. HBM is the important one: the core can look cool while the memory is already hot.

A separate surprise was Windows Task Scheduler. The fan-curve and guard tasks were once terminated by "someone" with code `0x41306`, and the fan sat at 40% while the card was at 65 °C. I restarted the tasks with `ExecutionTimeLimit=0`, `RestartCount=999`, and `StopIfGoingOnBatteries=false`. They have survived since.

{{< figure src="/img/v100-cardboard.svg" caption="Airflow schematic: a cardboard shroud directs the 140 mm Noctua fan into the V100 heatsink." >}}

## 150 W and the safety rails

The V100 wakes up with a **300 W** limit by default, and that limit resets on every boot. So there is a scheduled task, **"V100 power limit 150W"**: 30 seconds after boot, with retries for up to 2.5 minutes, it runs:

```bat
nvidia-smi -i 0000:02:00.0 -pl 150
```

The log is at `C:\ProgramData\v100\powerlimit.log`. You can check the task with:

```bat
schtasks /Query /TN "V100 power limit 150W"
```

Why 150 W and not 300? Because during generation the card barely draws about 50 W: a dense model is limited by memory bandwidth, not by power. The 150 W cap leaves headroom for prompt processing, where the compute load is higher. If I only ran prefill workloads, I might need more, but for generation it is not the bottleneck.

After the model stops, the V100 idles at ~300 MHz, ~25 W, ~43 °C.

## First tests

The first test was an old **Gemma 12B**. Not because it is good, but because I needed to know that the card is visible, the driver holds it, the software runs, and nothing crashes. For a first light test, that is enough.

Then I ran **Qwen3-14B Q6_K** (12,121,938,304 bytes) on the V100:

| Parameter | Value |
|---|---|
| Context | 48k, `--rope-scaling yarn --rope-scale 1.5 --yarn-orig-ctx 32768` |
| KV cache | q8_0, K and V |
| VRAM | 15,707 / 16,384 MiB |
| Prompt processing, pp512 | ~1,408 tok/s |
| Generation, tg128 | ~51 tok/s |
| Power during generation | ~50 W |

This is a dense model; the 3050 is not involved. 51 tok/s at 150 W is a normal result for a V100; the card is limited by memory, not by the power cap.

Later I tried splitting a 27B model across both cards: V100 + 3050, `-ts 0.88/0.12`, 192k context. It produced about **29 tok/s** — 42% slower than a single V100, but with six times the context. That is a separate story about the 3050 adding memory, not speed.

## What I learned

1. **The driver is a component.** You can build perfect hardware and ruin it with the wrong driver version. Volta plus a 3050 in one system is a narrow compatibility matrix, not "install the latest and forget".
2. **TCC and MCDM do not mix.** WSL2 is a dead end here. You need native Linux, and mine has not booted yet.
3. **The power limit resets.** Task Scheduler is not a one-time setup; it is another fragile service to monitor.
4. **Cooling is mechanical.** Cardboard and Noctua work, but they need attention; fan tasks can die silently.
5. **150 W is enough for generation.** The bottleneck is HBM, not the power supply.
6. **Windows tolerates, but does not forgive.** Tasks, drivers, TCC, MCDM — any of it can break after an update.

## Configs and commands

A snapshot of temperatures and power:

```bat
nvidia-smi --query-gpu=index,name,temperature.gpu,temperature.memory,power.draw,clocks.sm,utilization.gpu --format=csv
```

Check the power limit:

```bat
nvidia-smi -q -d POWER
```

The power-limit task:

```bat
schtasks /Query /TN "V100 power limit 150W"
schtasks /Run /TN "V100 power limit 150W"
```

Tasks that must survive in autostart:

- `V100 power limit 150W`
- `Fan curve V100`
- `V100 guard`
- `V100 clock curve`

## What next

- Finish the native Linux install and see what vLLM does on a V100 without the Windows driver circus.
- Compare 150 W and 200 W on long prefills: where the cap actually starts to hurt.
- Measure how much context the second card buys and when it starts running hotter than the V100.
- Write a separate piece about how the 3050 participates in layer splitting and why it is not "SLI for poor people".

If you have a similar scrap rig, tell me what your drivers look like. I suspect every person running a V100 at home has a story about 617.14 and cardboard.
