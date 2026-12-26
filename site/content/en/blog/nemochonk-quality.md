---
title: "NemoChonk-Nano and Muse-Glimmer-1.5"
date: 2026-12-26
description: "NemoChonk-Nano 95B and Muse-Glimmer-1.5 30B on V100: one is still below expectations for its class, the other cannot survive long agent loops."
tags: ["showcase", "nemochonk", "glimmer", "v100", "local-llm"]
draft: false
---

We were looking for a local everyday model — a general-purpose one that could turn a prompt into a finished product, not a narrow solver for isolated problems. We tested two candidates: NemoChonk-Nano-95B-A7B-Preview and Muse-Glimmer-1.5-30B.

## Muse-Glimmer-1.5

In our tasks, the model was not usable. It cannot survive long agent loops: on longer work it stops early, loses the thread, and does not notice its own mistakes. It ignores even very simple instructions — public reviews describe a request to “only edit the file” turning into an attempt to kill and restart a process, and “give me a plan first” leading straight to editing.

We ran P1–P5 on it several times and cancelled the runs at the very first tasks: Fluid did not work, Lighthouse fell apart. Retries on another quant and engine gave the same result. The model may be good at short tasks without long planning or complex reasoning chains, especially outside visual work — reviews praise its coding and token efficiency. But for everyday general-purpose work, where visuals, a long horizon and instruction-following matter, it was not for us.

Public discussions say the same: “pathologically token efficient / lazy AF”, “doesn't follow instructions well”, “hallucinates, has trouble keeping context”, “unable to call a tool”; in one test the model gave up after an hour and declared the task complete. These are anecdotal reviews, but they match our experience.

## NemoChonk-Nano

NemoChonk-Nano is also controversial. It shows something: in UD-Q4_K_XL on llama.cpp the result was weak, while the Ultra quant from Strata on the improved engine was noticeably better — it stopped breaking the scenes that used to fail. But for a 95B model, the result still feels weak.

People often praise NemoChonk for instruction-following, long-horizon work, tool calls and the role of a planner/orchestrator. They criticise it for literalness, heavy context consumption, loops on hard tasks and vision that trails Qwen4. There is hope that the final post-trained release will fix much of this — this is still a Preview.
