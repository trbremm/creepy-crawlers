## 2026-12-09 20:25 — Clown world: when does choosing the grain of an attempt pay?


Owner 18:55-18:59: the clown exercise (reach a goal guided only by the audience; how people choose the grain of attempts, a full guessed
action vs small probes), "memories with more complex abstraction levels vs more basic acts", pain, dopamine. decide/PLAN.md step 12.

**Design and prediction (prediction from decide/PLAN.md step 12, made before the runs; this entry was written after them).** One trick per world (`decide/clown.py`):
disc R=8 m, hidden goal r=0.6 m, start >6 m away, audience = closeness gained per tick + noise 1.0, 6 ticks late; thorns (5, r=1 m) slow
and hurt. Attempt = walk L ticks, listen 8, keep heading if warmer else turn. Prediction: probes lose to listening overhead and noise,
long chunks overshoot, an adaptive grain (double on warmer, halve on colder) beats every fixed grain. **Wrong.**

## Results (256 fresh worlds 9000-9255 unless said)
One trick, 90-degree turner (`clown_baselines.json`): time to goal (s, of 120) / reached / pain s
- probe L=1 120/0%, L=2 113/26%, L=4 70/84%; chunk L=8 45.4/98%/5.2, L=16 56/91%, L=32 83/59%, L=64 102/30%/52
- adaptive 2-32 70.8/75%, search (turn back + halve on overshoot) 79/71%, loud (grain from crowd loudness) 68.5/84%
Better hand: judge on everything heard over the attempt, turn by acos(warmth) (`clown_baselines_acos.json`): chunk 16 43.8/99% best;
adaptive 69, loud 65, confidence grain 90. Per-world noise spread (x/4), per-world size spread (x/3), louder crowd near the goal: fixed
8-16 still best in every variant (128 worlds each, tried in the session, not kept).
**Cheat check** (`clown_oracle_acos.txt`, 128 worlds): grain = k x TRUE distance: k=.25 49.3 s, .5 53.4, 1.0 92.6, all worse than
fixed 16 (43.8). So in one trick the limit is finding the heading, not the distance: small corrections win and nothing pays for big acts.
-> One-trick world does not pay for choosing the grain. Logged as a failure of the world, not of a brain.

**A show of tricks** (`decide/clown_show.py`, 64 worlds x 12 episodes, KFAM familiar spots, goal from them with prob PFAM; scaffolds: the
bug knows where it stands and remembers found spots with counts). Hands share the acos search at grain 16:
search = no memory; chunk = memory gives the first heading only; full = one committed walk to the remembered spot, then listen;
trust = full only while guesses have paid (counter +-1, -3..3, threshold TTH).
| show | search | chunk | full | trust (TTH 0) |
| PFAM .95, K1 | 42.7 | 31.1 | **19.1** | 23.7 |
| PFAM .6, K1 | 43.5 | 35.1 | **29.3** | 32.9 |
| PFAM .15, K1 | 43.6 | **39.2** | 39.8 | 39.8 |
| mix (.95/.15 per world), K1 | 43.9 | 35.1 | **28.0** | 31.8 (TTH -2: 28.7) |
| mix, K2 | 43.0 | 38.2 | **34.8** | 36.9 |
(s.e. 0.6-1.5 s.) Memory pays (19-35 s vs 43). The full guess pays when tricks repeat (19 vs 31) and costs only 0.6 s when they rarely
do (39.8 vs 39.2, inside noise). So "always guess the full act" wins and the trust counter has nothing to save. Reached 98-99% everywhere.

## Reading
- Grain only matters when there is a hypothesis to commit to (memory). Without one, small corrections win (owner's probing people).
- A wrong full guess is nearly free here: walking 8 m the wrong way on a small disc costs little and the thorns only slow. For trust /
  dopamine to matter, a wrong committed act must cost: pain (step 15), a bigger stage, or guesses that block listening.

## Next
Pain as the cost of a wrong committed act (blind walk through thorns hurts more; pain aborts the chunk); then trust from a prediction
error (dopamine scaffold, step 14) and the two-way counter (step 13) must beat "always guess" on the mixed show.
