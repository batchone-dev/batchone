---
title: "Our own benchmark: trying to make Qwen4 fail"
date: 2026-12-17
description: "60 private tasks, hidden tests, WSL and an agent loop: Qwen4 35B-A3B scored 83%, LFM3-1.7B scored 5%. Why a hard time limit is a bad metric and what we learned about difficulty."
tags: ["benchmark", "agents", "qwen4", "local-llm"]
draft: false
---

We wanted a simple answer to a simple question: how well does a model work as an agent when there are many different tasks and little time? Using an existing benchmark is a bad idea: public tasks eventually end up in training data, and the next models will be trained on them too. So we decided to build our own set: private tasks, hidden tests, an agent loop, and no manual review.

This is a note about how we built it, how many times it beat us, and why we eventually had to change not only the tasks but also how we count results.

## What we wanted to measure

Three things matter for a local model in agent mode:

- **intelligence** — can it understand the task and produce working code;
- **attention** — can it keep track of a long context when one folder contains dozens of tasks;
- **planning** — can it choose an order: finish the quick wins first, leave the hard tasks for later or skip them when time is short.

The setup: a separate WSL2 distro `BatchOneBench`, user `bench`, workspace `/bench/workspace`, and hidden tests in `/bench/private`, readable only by root. The model gets one prompt: "there are N tasks in the folder, each has a `task.md`, start working." After the agent stops, we run the tests and count only fully solved tasks. Model claims like "all done" mean nothing: if hidden tests fail, the task is not solved.

## How the set grew

We started with 12 small tasks: a log parser, a sliding-average bugfix, CSV handling, a SQLite report, a hash chain, an HTTP client, a queue, a CLI, intervals, JS validation, regex, and a web API. The first DeepSeek run scored 8/12; after fixing ambiguous test expectations it was 11/12, or 92%. Clearly that was a warm-up, not a benchmark.

We added 38 more: TTL LRU, SQLite migrations, a CSV parser, a stack VM, an HTTP API, a template engine, a token bucket. On 50 tasks DeepSeek scored 44/50 = 88%, and Qwen4 35B-A3B scored 42/50 = 84%. Qwen finished everything in a few minutes; the 60-minute budget never became a constraint.

Then came a separate hard track: five "just hard" and five "ultra" tasks — a mini bank with SQLite and concurrency, a WAL store with crash recovery, a DAG scheduler, a failover proxy, an interpreter. Qwen solved 4/5 and 5/5. After clarifying two ambiguous test contracts, 5/5 and 5/5. LFM3-1.7B scored 3/60 = 5% on the 60-task set and honestly said it could not finish.

The current picture:

| Set | Model | Result |
|---|---|---:|
| 50 mvp tasks | Qwen4 35B-A3B | 42/50 = 84% |
| 60 tasks (`full_v1`) | Qwen4 35B-A3B | 50/60 = 83.3% |
| 60 tasks (`full_v1`) | LFM3-1.7B F16 | 3/60 = 5% |
| 5 hard pilots | Qwen4 35B-A3B | 4/5 = 80% → 5/5 after test fixes |
| 5 ultra pilots | Qwen4 35B-A3B | 5/5 = 100% |

The unpleasant part: Qwen4 35B-A3B, which runs locally at 150+ tokens per second, was much stronger than we expected. It does not just solve tasks: it reads all the `task.md` files, makes a plan, writes implementations, runs checks, and comes back to whatever broke.

## Why a time limit is a bad metric

At first we thought 60 minutes was a lot and considered cutting it to 30, 20 or 15. We plotted the curve: Qwen4 had 22 tasks after 2 minutes, 32 by 5, 39 by 10, and 50 by 13.5. At 15 minutes it was still 50/60; at 30 minutes, still 50/60. The cutoff was not measuring difficulty — it was just cutting off the tail the model was not solving anyway.

Worse, a hard time limit punishes slow models. A new model may be smart but run at 10 tokens per second; give it 15 minutes and we measure the hardware, not the ability to solve. So we separated two things:

- **result** — verified solved / total only; no self-report;
- **time and speed** — separate metrics: time to solve, turns, tokens, tokens per second.

The safety timeout remains only as protection against a hung run — 4–6 hours. It does not affect the score. A slow model may solve more and score higher; we report its speed next to it, but do not turn speed into a penalty.

## Why there is no failed line on the chart

On the "Full solves" chart there is no separate failed line. A failed or unfinished task does not increase the counter: it stays at zero. If the model wrote "done" but hidden tests fail, it is not solved. The only honest chart is cumulative **verified** solves, and failed should be reported separately: how many tasks were unsolved when the run stopped.

During a run we snapshot the workspace every 20 seconds and run the hidden tests. That gives the curve: how many tasks are actually verified at each moment. At the end we report the final percentage and the list of failures. No manual review: tests only.

## What we learned

1. **Volume without difficulty does not work.** Qwen finishes 50 small tasks in minutes. 60 tasks too. We need large multi-component tasks, not twenty more parsers.
2. **Hidden tests must be unambiguous.** Several times the model failed not on complexity but on an unspecified return shape. That was our spec bug, not its failure; fix those tests instead of celebrating a low score.
3. **Planning is visible in the curve.** The model quickly collects easy tasks, then the curve plateaus as it hits the hard ones. That is more interesting than a single final number.
4. **Compare models without a hard cutoff.** Otherwise we compare inference speed, not quality. Keep a safety timeout, though, or a weak model may loop forever.

## What next

We still need 30–50% on Qwen4 — it is currently too good for our set. Next: a hard tier v3 of bigger tasks and more volume, with no time cutoff. Then three runs per model and a shared chart, as in proper benchmarks: average out the noise and compare slow and fast models fairly.

We do not publish the tasks or the hidden tests. If anything changes, only aggregate results and conclusions will appear here.
