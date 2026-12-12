## 2026-12-12 11:33 — Blind lantern fly handoff comparison

The [benchmark](../../fly/creature_handoff/README.md) and its [prediction](1114-prediction-for-the-blind-custom-creature.md) precede this round. The holdout was sealed before launching workers. Its SHA-256 is `260df0decf4af9d8b10ed25ab7b81b613a47644955d8833fc83c38ec3de2c1e3`. In the measured round, workers 01, 02 and 04 randomly received the method packet, and 03, 05 and 06 received the API packet.

The Windows sandbox failed to give a setup session access to its packet. An initial mediated batch was excluded before any holdout scoring because a broker bug counted some requests to view the common flight constants as simulator invocations. The measured batch started six new sessions on the same sealed holdout, supplied the benchmark runtime and constants up front to both arms, and charged only requests to run complete controllers. The six measured sessions used the same Codex CLI defaults with shell tools disabled. The supervisor supplied packet files through the prompt and ran requested development invocations on the identical local evaluator, returning its output to each original session. Sessions did not receive any supervisor files, holdout feedback or other submissions. This tests the methodology under a mediated build workflow. It does not measure agents navigating the repository or debugging with an unrestricted terminal.

All six submitted runnable controllers and each used all three development invocations. The evaluator scored the frozen copies with `python fly/creature_handoff/benchmark.py score <frozen-submission> <holdout.json> <score.json>`.

| Packet | Qualified sessions | Hungry visual passes per session | Hungry quiet passes per session | Sated visual passes per session |
|---|---:|---:|---:|---:|
| Method and API | 3/3 | 12/12 | 0/12 | 12/12 |
| API only | 3/3 | 12/12 | 0/12 | 12/12 |

Each oracle also captured in 12/12 hungry flights. Every visual submission captured in all six cluttered scenes and stayed inside the safety envelope in all 24 visual flights. The scenes are nested within each of six independently built controllers, so the unit of comparison between packets is the session.

All six readers used temporal differences and ring geometry to identify the pulsing food source. All retained the frozen motor board. Five relied on geometry for the bearing, including one that computed a shelf-eye arrow but did not use it to steer. One API submission retained the shelf eye as a fallback. No session trained a reader. Method sessions 01 and 02 first used the raw shelf eye, missed the cluttered development capture, then held the pilot fixed and isolated the pulse. Method session 04 started from pulse geometry and used matched next-edge comparisons to diagnose contamination between pulses. All three method notes separated fixed cue or mirror checks from live flight. The API submissions reached the development and holdout bars through the same general pulse-difference idea. The completed behavior still uses supplied hunger, simulated brightness and body sensing, and handwritten pursuit and hover rules.

The handoff replicated across six fresh sessions and the qualification measure saturated. The round supports repeatable assembly of this bounded creature and provides descriptive evidence about how agents diagnose the cue. It does not determine whether the methodology improves the probability of success. [Frozen submissions and development records](../../fly/creature_handoff/results/20261212/) · [Score summary](../../fly/creature_handoff/results/20261212/summary.json).

