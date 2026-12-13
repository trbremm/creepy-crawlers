## 2026-12-13 17:01 — Noisy taps: vote per vernier ring (prediction)


**Question.** PR 338's learner copies one heard interval T into the vernier contacts (T mod p, T mod q). A jittery tapper hears T+e. Can the contacts average the noise without a pq-cell table?

**Lookup.** `python lookup.py vote noisy interval tap jitter`: no lesson or part. Pool lead on the BOLT tap ear (sensor noise) is the later consumer. L141 (rewire while the spark sits at the contact) is kept: the learners below only decide WHERE the contact goes.

**Learners compared** (`autobrain/dna/noisy_beat.py`, plain Python, 1000 trials per cell, seeds 0-2):
- last: the PR 338 learner (contact = last interval's residues).
- full: a pq-cell histogram of intervals, read its mode (upper bound, pq counters).
- ring vote: one counter per ring cell (p+q counters), each ring reads its own mode, CRT joins them.
- ring step k: each ring has p*k sub-cells; the contact moves one sub-cell toward the heard residue (circular sign), read rounded. Learning rate = 1/k, made of ring resolution, not a number.
- mean: rounded running mean of intervals (needs a number register, control).

**Noise.** Jitter uniform in {-w..w}, w = 0,1,2,3; and a 10% chance of a wild tap (uniform 1..pq). Rings 7x8 (pq 56) and 9x11 (99); beats random.

**Predictions (written before running).**
1. ring vote = full exactly while 2w+1 <= min(p,q) and noise is unimodal at 0: the noise lives in one number, residues are its marginals, the marginal mode is the residue of the joint mode. Cost p+q vs pq counters.
2. ring vote breaks when 2w+1 > min(p,q) (jitter wraps the small ring) while full still holds.
3. last is wrong in about 1-1/(2w+1) of trials and with wild taps.
4. ring step k: right after ~k*w taps, wobble shrinks with k; recovery after a beat change takes ~k*distance taps (rate-versus-stability trade). Vote is slow to forget (counts pile up).
5. mean fails with wild taps (one wild tap pulls it), vote does not.
What would change my mind: ring vote losing to full inside the wrap limit means residues are not independent enough to vote apart.

## Results

`python autobrain/dna/noisy_beat.py` (23 s per noise type; raw `autobrain/out/noisy_beat.json`, table `autobrain/out/noisy_beat.txt`). Accuracy after 40 taps, mean of seeds 0-2 × 1000 trials. "spike" = gap exact half the time, else flat ±w (a noise with a peak); "flat" = every error in ±w equally likely.

| noise | rings | w | wild | last | full (pq) | vote (p+q) | step8 | mean |
|---|---|---|---|---|---|---|---|---|
| spike | 7x8 | 1 | 0 | .67 | 1.00 | 1.00 | 1.00 | 1.00 |
| spike | 7x8 | 5 | .1 | .50 | 1.00 | 1.00 | .65 | .26 |
| spike | 9x11 | 3 | .1 | .51 | 1.00 | 1.00 | .89 | .14 |
| flat | 7x8 | 1 | 0 | .33 | .33 | .32 | .92 | 1.00 |
| flat | 9x11 | 2 | .1 | .19 | .19 | .15 | .58 | .15 |
| flat | 7x8 | 5 | 0 | .09 | .08 | .01 | .02 | .68 |
| any | both | 0 | .1 | .90 | 1.00 | 1.00 | .99 | .13-.22 |

Against the predictions:
1. **Held for peaked noise, failed as written for flat noise.** Vote equals the full table to two decimals in every peaked row (p+q = 15 or 20 counters vs 56 or 99). But I wrote "unimodal at 0" without noticing that uniform jitter has no mode: with flat noise every mode reader (full table included) is a coin over 2w+1 answers, no better than one tap. The table is not what fails; the noise carries no peak to find.
2. **Wrap limit: held only for flat noise.** Flat w=5 on the 7-ring (2w+1 = 11 > 7): vote .01 below last .09. Peaked w=5: vote still 1.00, the peak survives the wrap.
3. last held: ≈1/(2w+1) flat, ≈.5-.67 peaked, .90 with 10% wild taps.
4. Walking contact (one sub-cell per tap, ring of p·k sub-cells) is a running median: on flat noise it is the only ring-local learner above one tap (step8 .92 at w=1, .58-.71 at w=2) and it breaks once 2w+1 reaches the smaller ring (7x8 w=3: .14). Rate-versus-stability held: relearn median taps 3/5/10/20 for k=1/2/4/8 at w=0, but on 7x8 only 88% settle at all: a contact exactly half of an even ring away has no way to choose (the 8-ring tie; same shape as L72). 9x11 (odd): 100%.
5. Held: mean wins on clean flat noise (1.00 at w=1) and collapses with wild taps (.13-.30), vote does not move. Vote never forgets: after 30 old taps it takes 30-31 new ones (median) to switch.

**Reading.** The noise sits in one number (the gap) and the residues are its shadows on each ring, so each ring can vote alone and still find the peak a full table would find; that is the vernier's p+q economy surviving noise. What no ring-local rule can do is invent a peak: flat noise needs a centre (median walk or mean), which costs either resolution (k sub-cells) or a number register. Human taps are each jittered, so their gap noise is a difference of two jitters and peaked: the vote fits taps.

**Toy.** docs/volume/learnbeat.html: "Learn by" (last gap / vote on each ring, labelled study), "Shaky hands" (each tap 0 or ±1 tick off), vote dots inside the clock rings, Clear votes. Playwright: 4/4 traces still match; gaps 12,12,13,12,11,12 read every 12; no console errors.

**Not done.** The vote is plain Python, not an engine circuit (counters + argmax on a ring need a chooser; L72 says give it a ring-wide summary). Next: compile the vote with a ring-wide max, then the learner behind BOLT's tap ear.
