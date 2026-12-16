## 2026-12-17 00:11 — A point can feel its own loops only when the volume babbles

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L102 A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps between points:
  lesson L24 Volumes must average, not sum: a summing part works only at its trained density and point places. **Do:** density-averaged links (`DenseStrip(norm=True)`) and a mixed-density school for every new 
  lesson L162 A body learns by pushing only what lives in its own senses and clock: six pushes gave a hidden BOLT its speed scale, floor, lag and reading age (80/80), never its ruler or aim (stops on a mark 13
  reflex L233 (you changed volumes/chorus_loops.py) Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch di
  reflex L237 (you changed volumes/chorus_loops.py) Zeta factorability is about loops only: cutting every crossing link that carries B into A made det(I−J) exactly the product of the halves' (crossing walks 0 at every length, 3 seed
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 00:10 Amsterdam: *I want this to guide self growth ultimately.* That rules out every instrument used so far: the zeta defect and the resolvent's blocks need the whole matrix. The local version of the same quantity is a point's own echo, the diagonal of J^n: the weight of its own closed walks of length n. A point that never hears itself again sits on no loop. So, before any growth rule: **can a point read diag(J^n) off its own activity?**

## Measured, 600 points, 3 seeds (11-13), 8,000 ticks

Per point, the autocorrelation of its own state at lag n, ranked against the exact diag(J^n) of its settled Jacobian (Spearman across the 600 points, mean ± sd over seeds):

| Lag | shared input (the usual world) | babble (own noise only) |
|---|---:|---:|
| 1 | -0.015 ± 0.021 | -0.015 ± 0.031 |
| 2 | 0.282 ± 0.037 | **0.719 ± 0.029** |
| 3 | 0.169 ± 0.057 | 0.665 ± 0.054 |
| 4 | 0.185 ± 0.037 | 0.557 ± 0.099 |
| 5 | 0.038 ± 0.056 | 0.529 ± 0.086 |
| 6 | 0.125 ± 0.015 | 0.475 ± 0.112 |

Lag 1 is 0 by construction: no point links to itself, so diag(J) = 0.

**Under a shared drive a point cannot read its own loops** (0.28 at best, falling to noise): every point hears the same input, so what comes back is mostly the world, not itself. **Babbling with independent noise and no shared drive more than doubles it** (0.72 at lag 2, still 0.48 at lag 6). It is the same trick as the rolling ear's own-push copy (L148) and the shared air's own-voice copy (L216): to hear yourself, you must be the only one making that sound.

A grown reading: a volume that wants to grow by its own loop structure has to babble, and it has to babble while the world is quiet. That is a reason for something like sleep that does not come from consolidation at all.

## Also measured: the direction-aware zeta (owner's "orthogonal channels")

`reach` in `volumes/chorus_loops.py`: the blocks of (I - J)^-1, which sum every path from one half to the other. On the 30 runs of [chorus-zeta](../../chorus-zeta/README.md) it is exactly 0 in the direction that was cut (oneway 1.0: B to A = 0.00, A to B = 1,553), so it separates "A cannot reach B" from "they cannot reach each other", which the symmetric defect cannot. Its *value* is as noisy as the defect's (Spearman with cross-talk +0.36 and +0.50, against +0.12 and -0.05 for the defect): the resolvent is near-singular when the radius is near 1. Structure exact, magnitude useless, for the third time on this line.

## Step 2, run straight after (owner 00:15: "I want you to do 2 right after autonomously")

`python -m pandora grow "I want this to guide self growth ultimately" --body Frankenbolt --test chorus_grow --out chorus-growth`, 3 seeds x 4 arms, ~2 min. Each point starts with 6 of its 12 candidates, babbles, and opens a link when its echo is under 0.35 or closes its weakest when over 0.75. Write-up: [chorus-growth/README.md](../../chorus-growth/README.md).

| Arm | links | score of 40 |
|---|---:|---:|
| echo (the rule) | 5,765 ± 376 | 16.11 ± 0.30 |
| random, matched counts | 6,092 ± 699 | 16.06 ± 0.42 |
| no growth (6 links) | 3,600 | 12.66 ± 1.03 |
| every link open (12) | 7,200 | 14.81 ± 0.48 |

- **The volume stops by itself.** From 3,600 links it settles near 5,800 and holds (last episodes: ~15 opened, ~15 closed). Nobody set that number; it is where the echo band balances. It beats the sparse start by 3.5 and the fully connected ceiling by 1.3.
- **Which points grow does not matter here.** The matched random control ties, although the rule leaves the points far more unequal (links per point spread 3.4 against 2.3, range 1 to 12). What the rule supplies on this task is the amount, not the choice.
- Prediction I got wrong: I expected the rule to beat random, because the echo is informative about loops (0.72). It is informative and still not useful for choosing, which says the task does not reward specialised points. The two-stream world of round 3 is the obvious place to look for one that does.

## Next

1. Two-stream world, where the halves have different work, to see whether choosing points ever pays.
2. The echo falls with lag; check whether the lag where it dies matches the ~9-bit memory horizon measured in round 2.

Run: the tables above come from short scripts over `mendel.chorus` and `volumes.chorus_loops` (`own_echo`, `reach`); the babble arm sets the drive to independent per-point noise (amplitude 0.3) with no shared bit stream. Neither is a Pandora route yet; the growth test will be one.
