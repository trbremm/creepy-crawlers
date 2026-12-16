## 2026-12-16 21:31 — Talking organs grown by Mendel onto Spark and Yang: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L124 (you changed added line matches ~recency|reversal|attention|recall) Memory read by a mean cannot change its mind: after two cues swapped, attention over the day recalled the new place 0.00-0.01; fading enough to fix it forgot one-off lessons (.82-.
  reflex L208 (you changed pandora/__main__.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 21:23 CET, after I said the first study (PR 425, logs 2107/2114) had not gone through Pandora: "Do it" (grow the organ as a Mendel genome into Spark and Yang, run the air experiment in the twin, everything disconnected, with restart). Signed claude:n0rrc6. Written while the runs were starting (20:31 UTC), before any result came back; the only numbers seen were a 6,000-round smoke test of seed 1 (relay .27 → .84, air .26 → .36 by 1,000-round blocks).

## What is supplied by whom

- **Mendel** `mendel/talk.py`: genome `talk-organ-v1` (pitches, ticks, sectors, ear grid/span/width, own_copy, eta_voice, eta_act, expectation, initial, seed). Data only, ranges checked, read back after growth. Grown onto `mendel/partners.py` founders: Spark (Yin, BOLT) and Yang (SPRK+). No code meanings, no first move.
- **Live volumes** `volumes/talk.mjs` wrapped around each founder's own volume (effort / Yang Aster, with the ring memory of `pandora/rings.mjs`). The organ owns the message port and the IR byte (3 bits, as the partner link) and a heading want; the founder's volume keeps every other action (wandering between rounds, lights, its own learning). The reward is the change of a shared energy port, read inside the organ (three-factor rule).
- **World** `pandora/talk_air.mjs` (open floor, `docs/sphero/twin.mjs` physics, motor tau .21 / .18 as the Prism arena): bell, compass (Yin: lit sector, Yang: warm sector, 4 sectors), air (relay or sum + noise .15), energy store. Named scaffolds: hold still while talking; during the 5 roll ticks drive at 80 units (sim only; hardware cap 20) along the wanted heading. Feeding is judged from where each body actually went.
- **Pandora** `pandora/talk_air.py`, `python -m pandora grow "<goal>" --out frankenbolt-air --body Frankenbolt --test talk_air`, `python -m pandora verify frankenbolt-air`. Every run in `node --permission`, fetch/sockets counted as failures. Restart: a 1,500-round life saved and rebuilt at 750 must end in the same final hash as an uninterrupted one.

## Arms

relay, air, air + own voice (the ear sheet chosen by the existing `applied_ir` feedback). Seeds 1–3, 40,000 rounds each, then 2,000 frozen rounds each for live, cut (deaf air), shuffle (pitches scrambled, timing kept) and, for the copy arm, the copy cut.

## Lookup

L208 (a toddler bypassed its brain): checked: the only bypass here is the named steer, which only follows the organ's want; cut and shuffle must drop feeding to .25 or the want is not what feeds them. L148/L216: own-voice copy expected to help again. L212: shuffle keeps timing.

## Predictions

1. Restart exact in 9/9 (else nothing else counts).
2. Relay: both fed ≥ .9 in ≥ 2/3 seeds by 40k (bodies make it slower than the bare sim).
3. Air: lower than relay in 3/3 seeds and lopsided in ≥ 2/3, as in the bare sim (PR 425).
4. Air + own voice: between them; I expect it still behind relay at 40k (the copy arm needed 150k in the bare sim).
5. Cut and shuffle: every taught listener near .25. Copy cut in the copy arm: falls toward the plain-air level.
What would change my mind: the founders' own volumes (wandering, lights) breaking the code, e.g. relay < .5 at 40k.
