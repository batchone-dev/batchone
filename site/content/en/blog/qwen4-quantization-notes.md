---
title: "Qwen4 35B-A3B: Quantization, BF16 and the Cost of Reasoning"
date: 2026-12-07
description: "Five visual scenes, Q4_K_XL versus BF16: an unexpectedly close result and a hypothesis that the model does not spend enough tokens on reasoning."
tags: ["qwen4", "quantization", "local-llm", "showcase"]
draft: false
---

Some models fail in a predictable way: apply aggressive quantization and the scene turns into mush. Qwen4 35B-A3B behaved differently. We ran five visual prompts through three variants: BF16 in the cloud, UD-Q4_K_XL locally on Strata, and IQ3_S. The expectation was simple: BF16 first, Q4 close behind, IQ3_S as the compromise. The result was less convenient.

## What we compared

Five Showcase prompts: fluid ink, a lighthouse, a sandbox, an orbital garden and a clock. Each result is a self-contained HTML scene that the model writes and debugs in an agent loop. The evaluation is visual for now: one run per prompt, no blind comparison and no repeats.

| Scene | Q4_K_XL | BF16 | Comment |
|---|---|---|---|
| Fluid | better | — | different implementations; Q4 looks more coherent |
| Lighthouse | better | — | composition, detail and overall look |
| Orbit | better | — | Q4 is prettier |
| Clock | better mechanism | better composition | each has its own strong point |
| Sandbox | same | same | visually almost identical |

IQ3_S fell apart in the same scenes. That is not necessarily a verdict on one repository: a model of this class may tolerate such aggressive quantization poorly, or the cause may be the combination of quantization, engine and template. But the practical conclusion is simple: **Q4_K_XL looks like a good option in the current tests**. It does not lose to BF16 and looks better in several scenes.

The scenes are available in Showcase: [Fluid](/showcase/?model=qwen4-35b-a3b-gsq-iq3s&prompt=fluid), [Lighthouse](/showcase/?model=qwen4-35b-a3b-gsq-iq3s&prompt=lighthouse), [Sandbox](/showcase/?model=qwen4-35b-a3b-gsq-iq3s&prompt=sand), [Orbit](/showcase/?model=qwen4-35b-a3b-gsq-iq3s&prompt=orbit), [Clock](/showcase/?model=qwen4-35b-a3b-gsq-iq3s&prompt=clock). IQ3_S is in the model switcher as well; it is clearly weaker on the same five scenes, and we did not run P6/P7 because its basic logic was already falling apart. BF16 can be compared in the same place. The full Q4_K_XL run (7/7) is [available in Showcase](/showcase/?model=qwen4-35b-a3b&prompt=fluid).

## Why BF16 did not run away with it

The first explanation is noise. Five different prompts are not five repeats of the same prompt; visual judgment is subjective, and the agent loop adds variance. The second explanation is more interesting: BF16 and Q4 may be limited not by weight quality, but by how much the model actually thinks.

Qwen4 35B-A3B tends to economize on reasoning output tokens. If the model stops thinking before it has worked through a complex scene, the gap between BF16 and Q4 becomes smaller than quantization would suggest. Reports suggest that forcing a higher minimum reasoning budget improves results noticeably, but that is still an external observation that needs reproduction.

Hence the working hypothesis: **the model is not revealing its full potential because of the reasoning budget, not because of the quantized weights**. If a chat-template or reasoning setting gives us a lever, Qwen4 may look very different — both BF16 and Q4.

## Be careful with aggressive quantization

Small models have less headroom. Aggressive quantization can cut not only weights, but also the ability to hold a long instruction, inspect its own scene and fix mistakes. That is why IQ3_S looks as if the model loses not a few percent of quality, but the ability to work at all.

This does not mean the format alone is to blame. Quantization has to be separated from the engine, the template and the agent environment. But the practical conclusion stands: for Qwen4 35B-A3B, do not start with the most aggressive variants. Q4_K_XL looks like a reasonable starting point.

## What next

- repeat the comparison with the same seed/temperature and several runs per scene;
- compare not only images, but reasoning-token counts, wall time and iteration counts;
- check whether the forced reasoning budget reproduces the improvement;
- inspect the chat template and the parameters set by the provider.

For now this is a note, not a verdict. But one thing is already clear: Q4_K_XL and BF16 never produced the kind of mush IQ3_S did. Even when the model makes a mistake, it notices it and tries to fix it. For a baseline, that is enough.
