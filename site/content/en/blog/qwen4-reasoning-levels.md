---
title: "Qwen4 at xhigh: why the default high is not enough"
date: 2026-12-13
description: "Five visual prompts at low, high and xhigh: time, tokens and the coarse errors high made in the agent loop."
tags: ["qwen4", "reasoning", "showcase", "quantization", "strata"]
draft: false
---

Qwen4-35B-A3B ships with **high** as the default reasoning level. For ordinary tasks that is reasonable, but in an agent loop with visual scenes high was the weakest of the three levels. Not because it thinks too little, but because it thinks a lot in the wrong direction: it loses cause-and-effect links, draws extra lines and breaks the mechanics of the scene.

We ran five Showcase prompts at **low**, **high** and **xhigh**. One run per prompt/level, the same agent loop, no manual edits.

## How we tested

- model: **Qwen4-35B-A3B**, **UD-Q4_K_XL** quant;
- engine: **Strata official 0.2.29**, engine **0.1.77**;
- context: 1M, 262,144 KV-resident tokens;
- five prompts: Fluid Ink, Lighthouse, Alchemy Sandbox, Orbital Garden, Clockwork Orrery;
- requested reasoning: `low`, `high`, `xhigh`;
- each run was a separate agent session with a browser, screenshot and `verify.md`.

This is not a blind test or a statistical study: one run per level. But the quality gap was coarse enough to see without statistics.

## Time and tokens

| level | median wall | total wall | median reasoning | median tool calls |
|---|---:|---:|---:|---:|
| low | 26.6 min | 174.4 min | 83,456 | 48 |
| high | 26.9 min | 146.2 min | 90,139 | 60 |
| xhigh | 26.8 min | 258.7 min | 80,602 | 58 |

The medians are almost identical, but the spread is huge. Clock at xhigh took **137 minutes** and 662k reasoning tokens; Orbit at low took 79 minutes. High does not look slower: it just spends more steps on some tasks and makes more mistakes.

## What the scenes showed

**Fluid Ink.** Low quickly produces a simple but alive scene. High makes a dim, fragmented image with a poor composition. Xhigh is the most coherent result: proper vortices, colour and movement.

**Lighthouse.** Low simplifies the scene into a decorative lighthouse. High tries to add complexity but makes coarse geometry and label errors. Xhigh gives the cleanest, most readable scene.

**Orbital Garden.** Low is sparse but tidy. High adds extra lines, labels and “orbits” that are not in the mechanics. Xhigh is cleaner and more consistent.

**Clockwork Orrery.** Low is a simplified clock. High breaks the mechanics: planets end up where they should not be and the mechanism does not hold together. Xhigh is the only version where planets, pendulum and body read as one system; it even added glass in the window with a highlight.

## What the code showed

After the runs we did a separate static review of all 15 HTML files and manually checked the key findings. It is not a full audit, but the coarsest defects were confirmed.

| Level | Main defects |
|---|---|
| low | Fluid: a bilinear dye-weight bug adds a regular brightness checkerboard. Lighthouse: the beam never leaves the lantern. Sandbox: a steam-drift bug. Clock: gear centres do not match pitch radii. |
| high | **Clock: all six planets render as Saturn** — a closure reads the last `pl`. Orbit: trails get an extra segment to `(0,0)` — the lines from the centre. Plus escapement/pendulum desync and comets that are never removed. |
| xhigh | Sandbox: resize loses `life[]` and `shade[]`, so fire dies and steam condenses. Orbit: pinch adds new bodies. Fluid: drawing while paused is not applied. Lighthouse: the scene clips on narrow viewports. |

The main point: high is broken in the code as well as visually. Xhigh is the best result, but not flawless; low is faster but has subtler artefacts.

## Conclusion

For complex visual tasks that require code, spatial reasoning and multi-step planning, **xhigh was the best level**. High was not “slightly worse”: it produced coarse errors that xhigh never showed. Low is sometimes faster and cheaper, but unstable: one scene looks fine, another is reduced to the bare minimum.

For runs like this, do not trust the default high; set **xhigh** explicitly and judge the resulting scene, not just the clock. Timing and token data are in the [BatchOne dataset](https://huggingface.co/datasets/BatchOne/v100-inference-bench) (`reasoning_sweep` config).

## Screenshots

{{< figure src="/img/uploads/reasoning-sweep-fluid.jpg" alt="Fluid Ink: low, high, xhigh" caption="Fluid Ink. Left to right: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-fluid-xhigh.jpg" alt="Fluid Ink at xhigh, close-up" caption="Fluid Ink, xhigh. A live-scene capture: the pointer sets the direction of the flow, blue and gold ink." >}}

{{< figure src="/img/uploads/reasoning-sweep-lighthouse.jpg" alt="Lighthouse: low, high, xhigh" caption="Lighthouse. Left to right: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-sand.jpg" alt="Alchemy Sandbox: low, high, xhigh" caption="Alchemy Sandbox. Left to right: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-orbit.jpg" alt="Orbital Garden: low, high, xhigh" caption="Orbital Garden. High adds extra lines and labels." >}}

{{< figure src="/img/uploads/reasoning-sweep-clock.jpg" alt="Clockwork Orrery: low, high, xhigh" caption="Clockwork Orrery. High loses the planet mechanics; xhigh holds the scene together." >}}

### Open the live results

| Prompt | low | high | xhigh |
|---|---|---|---|
| Fluid Ink | [low](/reasoning-sweep/low/P1.html) | [high](/reasoning-sweep/high/P1.html) | [xhigh](/reasoning-sweep/xhigh/P1.html) |
| Lighthouse | [low](/reasoning-sweep/low/P2.html) | [high](/reasoning-sweep/high/P2.html) | [xhigh](/reasoning-sweep/xhigh/P2.html) |
| Alchemy Sandbox | [low](/reasoning-sweep/low/P3.html) | [high](/reasoning-sweep/high/P3.html) | [xhigh](/reasoning-sweep/xhigh/P3.html) |
| Orbital Garden | [low](/reasoning-sweep/low/P4.html) | [high](/reasoning-sweep/high/P4.html) | [xhigh](/reasoning-sweep/xhigh/P4.html) |
| Clockwork Orrery | [low](/reasoning-sweep/low/P5.html) | [high](/reasoning-sweep/high/P5.html) | [xhigh](/reasoning-sweep/xhigh/P5.html) |
