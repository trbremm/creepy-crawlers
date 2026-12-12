## 2026-12-12 11:47 — Blind rhythm fly shelf gap comparison

[Prediction](1143-prediction-for-the-rhythm-fly-shelf-gap-handoff.md) · [Benchmark](../../fly/rhythm_handoff/README.md). The compiled motor parts and stroke-averaged flight body were kept. The missing part decides whether a stream alternates short and long intervals, using pulse events and tick duration. Food and reject sequences share their first short interval and count equal numbers of short and long gaps over full cycles. Neither total brightness nor the unordered interval counts identify the task.

The supervisor reference passed every fixed stream, hungry food flight, reject flight and sated flight on the public seed 72601. It rejected 12/12 incorrect lights with the order-sensitive part and 0/12 when only that port was opened. The quiet arm caught 0/12 food. An earlier preflight exposed a double call to the cadence part in the supervisor sensor. Evaluating it once per physical tick restored the intended timing before the measured sessions began.

We sealed the actual cases before worker tasks. The SHA-256 was `5b69a19698f65f7f1c337f3e41be0a60718264263ea3beb79415b3e01be6c1ad`. Workers 01, 02 and 05 were randomly assigned the method packet. The other three received the same assets and API. The CLI rejected an initial schema with a duplicate required field before returning any model responses. After correcting that field list we started six fresh supervisor-mediated sessions using the same workflow as the lantern fly. The agent turns received public packet material and their development results. They had no holdout or reference-controller feedback. The holdout has six timing profiles, each mirrored in two live starts, spread across three frozen board checkpoints.

All six agents froze runnable submissions. Scored with `python fly/rhythm_handoff/benchmark.py score <frozen-submission> <holdout.json> <score.json>`. The original lantern handoff still reproduced its saved worker-01 score after adding the fixture hook.

| Packet | Qualified | Fixed food and reject passes per controller | Live food, reject and sated passes per controller | Development invocations |
|---|---:|---|---|---|
| Method and API | 3/3 | 12/12 each | 12/12 each | 3, 2, 3 |
| API only | 3/3 | 12/12 each | 12/12 each | 3, 2, 1 |

Every visual arm stayed within the flight envelope in 36/36 flights. Forcing only the cadence port open lost 12/12 reject flights for every controller and left food captures at 12/12. Quieting the bearing lost all food captures. Every agent used a handwritten temporal classifier for the new port. The common rule distinguishes two successive changes in interval class from a repeated class and releases its state after a longer gap.

One method agent's first run had 2/2 fixed food passes and perfect oracle flight, but 1/2 visual captures both with cadence active and with the gate forced open. The next development run recovered the capture with visual readout changes while keeping the cadence rule. That separates building the missing classifier from repairing the next link in the body. The task supplied the pulse alphabet, timing ranges and a precise acceptance test, so the result establishes that this kind of gap can be filled from a port contract. It leaves training a new field and finding an under-specified cue unmeasured.

[Frozen parts and scores](../../fly/rhythm_handoff/results/20261212/) · [Score summary](../../fly/rhythm_handoff/results/20261212/summary.json) · [Public preflight](../../fly/rhythm_handoff/preflight/public-results.json).

