---
title: "A $250 V100 in a desktop: three driver states and cardboard instead of a blower"
date: 2026-12-01
description: "A Tesla V100 SXM2 from AliExpress in a Windows machine next to an RTX 3050: BIOS, a driver matrix, a siren, a cardboard shroud and a 150 W limit."
tags: ["v100", "rtx-3050", "windows"]
---

The card arrived, I put it in the free x16 and powered the machine on. The board did not see the card: nothing in the BIOS, nothing in the OS. The first problem was the BIOS. Then came the drivers, and the whole thing ended with a cardboard shroud and a 150 W limit that the card knows nothing about.

{{< figure src="/img/v100-back.png" alt="Tesla V100 SXM2 16 GB" caption="The V100 SXM2 16 GB: one x16 slot, a blower and no display output." >}}

## The bench

Same machine as everywhere else on this site: a Xeon E5-2698 v4, 128 GB of DDR4 (the system sees 120, one channel is incomplete) and an MSI X99A MPOWER with a single full x16 slot. The V100 sits in it through an SXM2-to-PCIe adapter with a blower bolted on.

| Component | What it is | Comment |
|---|---|---|
| CPU | Xeon E5-2698 v4, 20 cores / 40 threads | Cheap cores, four memory channels |
| Board | MSI X99A MPOWER | One full x16, occupied by the V100 |
| RAM | 128 GB DDR4 (120 usable) | 8×16, one channel incomplete |
| GPU | RTX 3050 6 GB | Drives the display |
| OS | Windows 10 Pro 22H2 | That is how it happened |

The V100 has no display output at all, and under Windows it can only run in TCC mode: it computes and shows nothing. So the monitor stayed on the 3050, which also lends its 6 GB to the tensor split when a model does not fit in 16. The adapter limits the link to PCIe Gen3 x8, which does not matter much for one card: during generation it is bound by memory, not by the bus.

## BIOS

The board did not see the card because a server accelerator needs Above 4G Decoding and CSM disabled. I enabled both, and the card appeared.

Before installing any driver I checked that it was alive: I booted a portable Linux from a USB stick, where both cards work out of the box, and ran a memory integrity test. ECC reported zero errors. With used hardware from AliExpress this is not a formality, because a card with bad memory would have wasted an evening of driver work before I found out.

## Three states of the machine

Under Windows the machine lived in three states and switched between them on its own, without warning. In the first, the 3050 works and the driver sees only the GeForce, while the V100 sits there unrecognised. In the second, the V100 works and the monitor is black, so the only way in is AnyDesk or SSH. The third state lasted until the next reboot, after which the screen went dark again.

For those days, access to the machine depended on AnyDesk and SSH, because rolling back a driver only works if you can still reach the system.

The driver matrix turned out to be narrow, and that is the main reason the machine spent several days in the "black screen, SSH only" state. 617.14 shipped with the 3050 before the V100 and does not support Volta at all. 573.96 and 582.78 have MCDM for the V100, but their INF has no RTX 3050 (DEV_2584), so installing one leaves you without a display driver. 571.96 sees both cards but is old, and some engines refused to run on it. The current one is 576.57 from CUDA 12.9.1, which strata also requires.

That leaves two working versions, both with caveats. I stayed on 576.57 and kept the old oem7.inf in the system, because a rollback path costs one file. The practical rule is to check that the INF contains both Volta and the RTX 3050, and not to chase the newest release.

WSL2 is a separate story. It needs MCDM, while the V100 in this configuration lives in TCC, so there is no WSL2 on this machine and there will not be one while the card stays under Windows.

## First smoke test

The first model on the card was an old Gemma 12B, not because it is good but to check the whole chain: the card is visible, the driver holds, the software computes, nothing crashes.

Then Qwen3-14B Q6_K at 48k context: prefill around 1,400 tok/s, generation around 51 tok/s, and the card drawing about 50 W. Those three numbers already show where to look next, because a dense model during generation is bound by memory rather than by watts, so the power limit barely matters there.

Later I spread a 27B across both cards with `-ts 0.88/0.12` at 192k context. The result was about 29 tok/s, 42% slower than a single V100, with six times the context.

## The siren

Once the card started computing, it turned out that the stock blower howls badly enough that you cannot stay in the room. I pulled the card for a couple of days: the noise outweighed the benefit.

It came back with a cardboard shroud I call "ECOCH", an ecologically clean cooling cover. It channels air from a 140 mm case Noctua straight into the V100 heatsink. It looks like a backyard hack and works better than it sounds.

{{< figure src="/img/v100-shroud.jpg" alt="V100 with a cardboard shroud and a Noctua fan" caption="The card at work: the cardboard shroud directs air from a 140 mm Noctua into the V100 heatsink." >}}

Around the shroud there is a small control setup. The fan curve holds 40% at 42 °C, 70% at 54 °C and 100% at 66 °C. The guard kills the engine at 75 °C and, on two consecutive readings at 80 °C, shuts Windows down. The clock curve caps the card at 1,530 MHz below 65 °C and drops it to 1,000 MHz above that.

Windows Task Scheduler produced its own surprise: the fan curve and guard tasks were once terminated by "someone" with code 0x41306, and the fan stuck at 40% while the card sat at 65 °C. Restarting the tasks with `ExecutionTimeLimit=0` fixed it, and they have survived since.

## 150 W

The V100 wakes up with a 300 W limit, and that limit resets on every boot. So a task called "V100 power limit 150W" lives in the scheduler: 30 seconds after startup, with retries, it runs

```bat
nvidia-smi -i 0000:02:00.0 -pl 150
```

Why 150 and not 300? During generation the card draws about 50 W because it is bound by memory, so 150 W is headroom for prefill, where there is more arithmetic. At idle it sits at about 300 MHz, 25 W and 43 °C.

## What it runs now

The card currently runs Qwen3.8-Flash-Next IQ3_S (GSQ-RCO) on the strata engine. The model weighs about 84 GB: experts are pinned in RAM, and the shared trunk plus hot experts stay on the card. Context goes up to 512K through YaRN.

Prefill stays in the 700–1,300 tok/s range and decode at 50–60 tok/s. In agent tasks, where context grows into the hundreds of thousands of tokens, the card holds around 65 °C on both the chip and the memory, and has never gone above 70–80 °C under load.

## What did not work, and what is next

Native Linux has not happened yet. Ubuntu from a stick gets to GRUB and never reaches the network, and the whole thing is paused. I also did not compare 150 and 200 W on long prefills, so I do not know where the limit actually starts to hurt.

The next sensible step is to finish Linux and look at vLLM, where the V100 runs without the driver roulette. The second topic is how the 3050 expands memory and why it is not a poor man's SLI. That deserves its own post, because two paragraphs will not explain it.
