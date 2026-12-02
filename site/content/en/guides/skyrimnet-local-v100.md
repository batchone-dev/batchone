---
title: "Fully local SkyrimNet: Gemma-4 on a V100, 2 seconds to speech"
date: 2026-12-01
description: "How SkyrimNet 1.3.1-rc1 moved onto a V100: Gemma-4-26B-A4B, StartLux-Decision on a 3050, PocketTTS and cloud-free dialogue."
tags: ["skyrimnet", "skyrim", "v100", "gemma4", "startlux"]
draft: false
---

Half a year ago I tried to run SkyrimNet locally on a 2070S 8 GB and a 3050 6 GB. The mod was lighter then, but 10–20 seconds of latency killed the immersion: an NPC replied after I had forgotten the question. On a 16 GB V100 the same stack finishes a full reply in 1.4–3.7 seconds, and speech starts in under two. That is already playable.

## What SkyrimNet is

SkyrimNet 1.3.1-rc1 is an SKSE plugin that adds NPC dialogue, memory, thoughts, diaries and voice output. It needs an OpenAI-compatible provider, and I pointed it at local servers: no cloud requests, no API keys.

## The hardware

The gaming machine stayed separate: an i7-12700KF, 128 GB of RAM and two RTX 2070 SUPER cards with 8 GB each. The models live on a second machine: a Xeon E5-2698 v4, 128 GB of DDR4 (the system sees 120), a V100 16 GB and an RTX 3050 6 GB at `192.168.0.23`.

The V100 sits at about 15.5 out of 16.4 GB, the 3050 at 5.2 GB. The old attempt on the 2070S and 3050 was not only short on memory: even the lighter SkyrimNet could not keep up with the game, and those 10–20 seconds were not a settings problem.

## Why one big model, not a zoo

The first plan made sense: a large model for dialogue, smaller ones for thoughts, memory, translation and the rest of the plumbing. Testing showed that the small models could not carry the quality and started fighting the main one: one rewrote a line, another rewrote it again in its own style. Every provider also meant a separate cache and a separate voice.

In the end all language work went to Gemma-4-26B-A4B. Only the decision model stayed separate, because it is a different kind of work: a fast choice, not prose.

## Gemma-4-26B-A4B

The main model is `gemma-4-26B-A4B-it-UD-Q3_K_M.gguf` on llama.cpp b12588, CUDA, V100. It has 26 billion parameters but only about four billion active: A4B is sparse activation, so the speed is closer to a 4B model while the quality is higher.

The launch is `-c 98304 -np 3` — three 32K slots — with `-ngl 99`, `-b 2048 -ub 1024`, `--cache-reuse 256`, `--jinja`, mmproj on the CPU, MTP at `n-max 4` and thinking off. The three slots give separate contexts for dialogue, memory and vision, but only one request generates at a time (`max_concurrent_generations: 1`).

Vision runs on the CPU: mmproj handles a 768 px frame in about 4–5 seconds and joins the queue when the slots are busy. It is not free, but it does not take VRAM away from the main model.

## StartLux-Decision

A decision is not text generation. It is a choice: who speaks next, what the mood is, who is being addressed. For that, the 3050 runs `StartLux-Decision-v1.1-4B-Instant-Q8_0` with an 8192 context. It is exposed through a systemone shim on `:8092`; SkyrimNet talks to `:8082`.

After several evenings I have not seen a wrong speaker or a similar miss. The model takes about 5.2 GB and does not get in Gemma's way on the V100.

## TTS

The voice comes from PocketTTS, built into SkyrimNet: Shtorm-PocketTTS-RU, bf16, language ru, about 12–15× real time on the CPU. Voices are taken from vanilla samples by voice type; there is a fallback when a sample is missing.

Streaming is the important part. Audio starts generating before the model has finished the whole reply, so the delay to the first sound is shorter than the full response time. Through Universal Translator, every line goes through the LLM and TTS, including vanilla dialogue: the original sound is muted, the text is rewritten according to `speechPattern` and sent to TTS. No silent-voice mods are needed.

## Timing

The log screenshot shows both models and the response times. In this session:

| Task | Model | Time |
|---|---|---:|
| Mood and decisions | StartLux-Decision | 1.6–2.0 s |
| Dialogue | Gemma-4-26B-A4B | 3.7 s |
| Vanilla line | Gemma-4-26B-A4B | 1.9 s |
| Meta/memory | Gemma-4-26B-A4B | 1.4 s |

{{< figure src="/img/skyrimnet-test.png" alt="SkyrimNet log with model names and response times" caption="SkyrimNet log: StartLux-Decision and Gemma-4-26B-A4B, 1.4–3.7 s per reply." >}}

These are full-response times, not time to the first token. Thanks to streaming, speech starts within two seconds; the worst case in the screenshot is 3.7 seconds for the whole reply. On the old hardware it was 10–20 seconds before anything started, and that felt like a broken conversation.

## What did not work

- **2070S 8 GB + 3050 6 GB.** The mod was lighter, but 10–20 seconds of latency and the lack of VRAM made the whole thing pointless.
- **Several models for different tasks.** The small models did not carry the quality, and routing plus different styles broke the coherence of the dialogue.
- **Hoping it would “just fit”.** It does not: three 32K slots, mmproj, TTS and vision already make a tight V100 budget, and it had to be assembled piece by piece.

## Launching

Two services run on the model machine:

```bat
Skyrim-Start-Gemma.bat
Skyrim-Start-StartLux.bat
```

The first serves Gemma at `192.168.0.23:8081/v1`; the second serves StartLux at `:8092/v1/systemone`. In SkyrimNet the provider `gemma-4-26b-a4b-it` points at 8081, and `startlux-decision-v1-1-4b-instant` points at 8092. All language slots go to Gemma; `decisions` go to StartLux.

TTS is enabled in `SkyrimNet.yaml` as `engine: pocket_tts`, model Shtorm-PocketTTS-RU, language ru. Universal Translator gets the global rule `spokenLanguage: ru`; without it the vanilla lines keep their old sound.

## The result

The result is a playable, fully local SkyrimNet: the V100 handles language, the 3050 handles decisions, PocketTTS handles the voice. A full reply takes 1.4–3.7 seconds, the first sound arrives in under two, and the cloud is not part of the chain at all.
