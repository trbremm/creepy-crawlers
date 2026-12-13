## 2026-12-13 09:00 — Vision ladder rung 5e: a two-layer medulla, delay and compare, design and predictions


Owner's choice (12-13 08:58, Director card "Choose how the fly eye should spot a small moving thing next"): **two-layer medulla (delay+compare)**.
Session claude:qrvqbe. Follows the rung 5d entry (15 one-layer medulla schools <= 0.63 direction under a one-column figure, while a hand
two-neighbour detector on the band-pass lamina reads 0.64-0.74; Codex's 04:50 check confirms the failure with the right lamina pairing).

**Design** (`vision/twolayer.py`): lamina glam_bp_s<L> frozen -> D (delay layer: hears the lamina's read-out one tick late through the
column port) -> C (compare layer: hears D one tick late through its port, and both lower layers through distance links). D and C are the
shelf slice part, density-averaged links, schooled together, 2,000 steps, 300 at 1x then 1/2/3x. Target: figure batches -> direction of each
column's slide (sign loss, half the figures oppose the bg); a quarter wide-field batches -> the slide (MSE). Arms: WARM (C from
gmed_port_s<seed>_bp, D fresh) and COLD (both fresh, SUF=_cold); pairs (seed, lamina) = (1,1), (5,2), (6,3). `figure_probe.EYE` hook added.
**Bar / predictions:** (1) direction under the figure >= 0.64 at 1-3x (the hand detector on this lamina, matched-scene figure) in >= 2/3
seeds of one arm, against the one-layer medulla on the same lamina (0.53-0.57); (2) wide-field sign within 0.03 of gmed_port_s*_bp at 1-3x;
(3) camouflage opposition locator <= 0.30. Would change my mind: (1) fails with the D layer's read-out carrying a delayed copy of the lamina
(check corr(D_t, lamina_{t-1})); then the compare layer, not the delay, is the limit, and a hand correlator scaffold is the honest next step.

### Results: failed in both arms

Direction under a one-column figure moving against the background (figure_probe 'oppose', 96 fresh worlds per density), opposition locator,
camouflage, wide-field sign (N12) at ½/1/2/3x; "one" = the one-layer medulla gmed_port_s<seed>_bp on the same lamina:

| run | direction 1/2/3x | opp locator | camouflage | wide-field ½/1/2/3x |
|---|---|---|---|---|
| one-layer s1 / s5 / s6 | 0.54 / 0.54-0.57 / 0.53-0.55 | 0.30-0.44 | 0.19-0.31 | 0.54-0.60 / 0.91-0.94 / 0.87-0.93 / 0.93-0.95 |
| two-layer warm s1 | 0.46 / 0.46 / 0.47 | 0.36-0.41 | 0.24-0.25 | 0.58 / 0.84 / 0.86 / 0.85 |
| two-layer warm s5 | 0.46 / 0.55 / 0.47 | 0.35-0.47 | 0.20-0.22 | 0.52 / 0.84 / 0.85 / 0.91 |
| two-layer warm s6 | 0.51 / 0.52 / 0.51 | 0.23-0.26 | 0.22-0.26 | 0.55 / 0.58 / 0.66 / 0.63 |
| two-layer cold s1 | 0.52 / 0.55 / 0.50 | 0.35-0.48 | 0.19-0.24 | 0.54 / 0.83 / 0.87 / 0.91 |
| two-layer cold s5 | 0.38 / 0.40 / 0.37 | 0.32-0.40 | 0.19-0.25 | 0.52 / 0.87 / 0.85 / 0.87 |
| two-layer cold s6 | 0.55 / 0.59 / 0.58 | 0.40-0.42 | 0.22-0.25 | 0.49 / 0.86 / 0.88 / 0.89 |

Prediction (1) >= 0.64: **failed 6/6** (best 0.55-0.59, cold s6). (2) wide-field within 0.03: failed (drops 0.03-0.30; warm s6 collapses
to 0.58-0.66). (3) camouflage <= 0.30: held. Values under 0.5 (cold s5 0.37-0.40) mean the column reports the BACKGROUND's direction.

**Mind-changer check** (`vision/twolayer_check.py`, 64 'oppose' worlds at 2x): does D hold a delayed copy of the lamina?
Warm s5: yes, clearly (corr with the lamina one tick back -0.83, R^2 0.83 from the lamina's last 4 ticks at the same and neighbouring
columns), and its compare layer still fails (0.46-0.55). The other five D layers carry little of it (|corr| 0.09-0.42, R^2 0.10-0.40).
So with a working delay available the compare layer is the limit: this slice part does not learn the product of a column with its
neighbour's delayed signal for a one-column figure. Per my stated rule, the honest next step is a named two-point correlator scaffold
(the hand detector as a geometric operation between neighbouring lamina columns), which needs the owner's go (it was option 1 on the card).
