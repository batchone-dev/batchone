---
title: "Methodology"
date: 2026-12-05
description: "How Showcase runs work: the agent loop, isolation, available tools and the limits of comparison."
layout: prompts
draft: false
---

Showcase is not a leaderboard or a reproducible benchmark. It is a set of identical visual tasks solved by models in an agent loop. Here is how a run works and what can and cannot be compared.

## How a run works

For each prompt, the runner creates a separate directory and starts Hermes Agent in the `showcase` profile. The model receives only `input/prompt.txt` and a short task: build one self-contained HTML scene, verify it in a browser and bring it to a working state.

The work is a loop, not a single answer:

- the model writes `output/index.html`;
- starts a local server and opens the page in a browser;
- checks that the canvas is not blank, the console has no errors, the scene animates and the main interactions work;
- fixes the code and repeats when something is broken;
- leaves `output/index.html`, `output/verify.md` and an `output/index.png` screenshot.

The result is what the model and the agent brought to a working state themselves. No human finishes the scene after the run.

## Isolation

Every run has its own working directory. It contains only the current prompt and its `output`; other prompts, previous results and project files are not shown to the agent. This prevents context contamination: the model cannot peek at another result and should not build its answer from it.

Important caveat: this is **working-directory isolation, not an OS sandbox or a container**. All runs use the same Windows user; the boundary is the working directory and the instruction. That is enough for a fair visual comparison; it is not a security boundary.

## Available tools

The profile enables four toolsets:

- **file** — read, write and search files inside the working directory;
- **terminal** — start a local server, run scripts and checks;
- **browser** — open the page, click, take screenshots, inspect the console;
- **vision** — inspect screenshots and confirm that the scene actually rendered.

There are no web-search or external-API tools in the profile. The HTML result itself must be self-contained: no external libraries, images, fonts or network requests. The browser and terminal are for verification, not for feeding the scene from outside.

## What matters when comparing

- **Same prompt.** Every model gets the same text and the same contract; we do not tailor the task to a model.
- **Same harness, maximum reasoning.** One agent profile, `max_turns: 999`; for every model we set the highest documented reasoning level (`xhigh`, `max` or `ultra`). If the maximum is unclear, we check the model/provider documentation first instead of silently picking a lower setting.
- **One run per model/prompt pair.** This is a showcase, not statistics: repeatability and variance are not measured here.
- **Different conditions outside the prompt.** BF16 ran in the cloud; Q4_K_XL and IQ3_S ran locally on Strata. Not only the weights differ, but also the provider, engine, hardware and agent behaviour.
- **No seed control.** Cloud providers and local engines do not offer identical reproducibility; the result is an illustration, not a reference.
- **Visual evaluation.** We look at composition, detail, animation and interaction; this is not pass/fail and not a blind test.
- **The timeout is 6 hours per task.** Local models run one at a time; cloud models use the available slots. A timeout does not automatically make a result final: the scene still has to be reviewed.

## What this is not

This is not an attempt to pick the best model in general. We compare how different models and quants handle specific visual tasks in the same agent harness. A better-looking result is a reason to look closer, not proof of superiority.

Below are the full prompt texts sent to the models.

