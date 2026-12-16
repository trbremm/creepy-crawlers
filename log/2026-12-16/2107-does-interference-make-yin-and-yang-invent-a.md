## 2026-12-16 21:07 — Does interference make Yin and Yang invent a language: design and predictions


Owner (12-16 20:04 UTC, via the coordinator): "I want to see if interference will force them to create language" — Yin (BOLT) and Yang (SPRK+). Thread "See if interference makes the Spheros invent language", signed claude:n0rrc6.

## Reading

Two simulated twins share one need that only talk can solve, and their voices travel through one shared air where simultaneous sounds add like waves (moiré-style sums, opposite phases cancel) instead of through Codex's clean relay (PR 424, `sphero/partner_link.py`, 3-bit codes). Nobody gives a code a meaning. The question: does a code form that carries each sender's private state, and does interference change *what kind* of code forms?

## Lookup and reuse

- `python lookup.py interference channel message language`: L212 (cross the current signal with its history before crediting a message) — I adopt it as the code-shuffle control below. Pool item "Variable channels change 37 matched commands" (Prism arena): influence there was not coordination; this study asks for coordination directly.
- `python lookup.py plastic reward hebbian`: nothing. `neurons/plastic.py` has schooled Hebbian traces but no reward (dopamine) factor. Spark and Yang (PR 424) have message ports but no learning that can tie a code to a need, so the supplier is missing: this study builds that organ ("talking organ") and tests it alone first.
- Vocabulary = 8 phases + silence = the same 3 bits as the partner link's IR byte, so a learned voice can later ride that port.

## Design

World per round: 4 corners. Only Yin sees which corner is lit (Yang's food). Only Yang feels which corner is warm (Yin's food). They share one energy pool: reward = mean of (Yang reached the light, Yin reached the warmth). Two talk ticks, then each chooses a corner (a frozen steer rolls the twin there: named scaffold, not part of the question).

Talking organ (one per ball, same genome, independent random start): points in a feature space with place fields. Eye ring (4) × clock (2) points drive a voice ring (9: 8 phases + silence). Ear = a sheet of points over the plane of the heard wave (15×15, place fields width .3, density-averaged), one sheet per tick, drives an act ring (4 corners). Choice = noisy competition on the ring (softmax). Learning in the organ: three-factor rule Δw = η·(R − R̄)·pre·(post_chosen − p), R̄ the organ's own running energy expectation. No backprop, no LLM, no shared weights.

Channels (noise σ = .15 per tick):
1. **relay**: each hears only the other (PR 424's link, idealised).
2. **air**: each hears the sum of both voices.
3. **air + own copy**: same air, but the ear sheet is chosen by its own last utterance (efference copy, as L148's listen-across-own-push).
4. **no need** (control): air, but each sees its own food. Talk is useless.

8 seeds each, 30,000 rounds. Measured on the last 2,000 (frozen) rounds: fed rate (chance .25), MI(own cue; own voice) and MI(partner's cue; own choice) in bits (max 2), overlap of speaking (P both voice on the same tick), vocabulary overlap. Controls on the frozen pair: **cut** (air silent) and **shuffle** (partner's voices taken from another round, same timing).

## Predictions (before running)

- P1 relay: ≥ 6/8 seeds fed > .9, speaker MI ≈ 2 bits. At least 1/8 seeds stuck in a partial (pooling) code.
- P2 air: slower and lower (median fed .6–.85). **Turn-taking appears**: P(both speak on one tick) well below what independent speakers would give, with each ball owning a tick in ≥ 4/8 seeds. Rival: they keep talking together with codes whose sums stay readable. The turn-taking index decides.
- P3 air + copy: close to relay, and simultaneous talk stays common (the copy removes the reason to take turns).
- P4 no need: speaker MI < .3 bits (interference alone does not force a language; need does).
- P5 cut and shuffle drop the listener to chance (.25) wherever a code formed; the speaker's own food is unaffected in no-need.

What would change my mind: air ≥ relay (interference *helps*), or turn-taking absent in air and present in relay.
