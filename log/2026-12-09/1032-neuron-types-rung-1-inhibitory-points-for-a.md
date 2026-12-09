## 2026-12-09 10:32 — Neuron types, rung 1: inhibitory points for a chooser ring (design and predictions)


Thread "Add neuron types, starting with inhibition" (owner "Yes" 10:27 to the coordinator's proposal; owner 10:28: types "don't need to
replace everything but since our goal is designed emergent intelligence they can be great tools"). Untyped points stay the default; a part
may tag some of its points. Cloud container (4 cores, 1 thread per run). Plan: `neurons/PLAN.md`.

### The primitive (`neurons/typed.py`)
`TypedRing` = the eye-style ring of `vision/stack.Stack` (one shared part per column, averaged links, density m with jitter 0.05). With
`KI=0` it is the untyped ring. Tags (fixed, not learned):
- **sign**: the last KI = 4 of the 16 points are inhibitory: rate >= 0 (relu(tanh)), cut out of the ordinary kernel, and send only
  non-positive links (Dale's law): `local` = a learned non-negative distance bump, negated, divided by m like every link; `pool` = every point
  hears -softplus(gain_k) x the MEAN rate of all inhibitory points on the ring (a broad inhibitory net; a mean, so the same at any N and m).
- **time constant**: inhibitory points leak at ALPHA x TAUI (0.3 = slow inhibition).
- read-out from excitatory points only.

### The school (`neurons/chooser_school.py`)
Pick ONE of several near-equal options, HOLD it while they flicker, LET GO when they vanish. 3 scenes x (30 ticks options + 10 blank).
1-5 peaks; 60% of scenes have the top 2-3 within 5%; every 4 ticks every height is redrawn within +-8%, so near-tied peaks keep swapping.
Target: from tick 8, a bump at one right peak (any peak >= 0.9 x the top), the SAME one to tick 30 (loss = min over right peaks of the
whole window); zero after release. N 12/16/20, density ½-3x (first 500 steps at 1x), 3,000 steps, noise 0.05.
Scores (N 16, 96 episodes = 288 scenes, fresh seed): one (arrow at a right peak), kept (every tick of the window on the same right peak),
released; also on ties only. Tests at N 12/16/24/32 and ½x-3x.

Hand references on the test scenes (`neurons/results/chooser_baselines.json`):

| reference | one | kept | one (ties) | kept (ties) |
|---|---|---|---|---|
| copy the field | 0.39 | 0.33 | 0.26 | 0.16 |
| field^4 | 0.53 | 0.40 | 0.27 | 0.13 |
| argmax each tick | 0.84 | 0.64 | 0.67 | 0.22 |
| argmax with hysteresis (hand rule) | 0.99 | 0.98 | 1.00 | 0.97 |

**Bar:** kept on ties >= 0.8 at N 16, 1x-3x, in >= 2 of 3 seeds (it must beat a tick-by-tick argmax, 0.22, by far).

### Arms (3 seeds each)
U untyped (KI=0); IL inhibitory local; IP inhibitory pool; IPS inhibitory pool, slow (TAUI 0.3).

### Predictions (written before any run)
- U: like CHOOSE (LOG 08:50): kept on ties <= 0.3, 0/3 reach the bar.
- IL: little better than U (local inhibition only reaches 2 columns; peaks are often further apart): <= 0.4, 0/3.
- IP: the classic winner-take-all shape (self-excitation + broad inhibition). If gradient descent finds the unstable symmetric point,
  kept on ties 0.6-0.9; I guess 1-2 of 3 seeds reach the bar.
- IPS: slow inhibition gives hysteresis (holding), so kept higher than IP, but release slower: I guess best arm.
- Risk: as in every ring school, a seed may sit at a constant output; the min-over-peaks loss may again learn a smeared bump between ties.
