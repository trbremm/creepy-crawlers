# A sense of delivered movement

Prediction #330 at 515e48de. L148 and the 1712 blocked substitution
failure require identical displacement AND command, with the old
reader still blind. L208 suggests measuring physical actuation. Reuse
the same active field, Voice body and learned one-tick copy. Add an
independent measurement across the actuator coupling. Predict that a
second forecast trained on delivered impulses can reveal external
contributions hidden from the command forecast. Test the supplied
coincidence readout against absent movement, added taps, passive motion,
partial replacement and matched replacement. A pickup after the external
force joins should lose the distinction. Test delay, noise and dropout.
Practice only on spontaneous motion. Development 11, replay 307/311/313,
fresh 401/409/419. Freeze before both panels. No hardware.

Development 11 caught 32/32 full and three-quarter replacements,
0/32 quarter replacements. Splitting an impulse into two additions
changed partial-motion samples by at most 2.23e-16. Require at most
1e-12 on split trials only and exact equality on complete substitutions.
Freeze. Also probe half strength and secretly replace a random half of
moves within a single otherwise identical continuation. Never send the
mask to the reader.

## Findings

In the fresh panel (401, 409, 419) the examiner randomly replaced 16
of each 32 spontaneous pushes. All 48 replacements were identified one
tick later at the correct contact. No false flags on the other 48.
All command sequences and every displacement sample matched the self
continuation exactly. The prior command-only arm reported zero external
events. The 307, 311, 313 panel repeated this result and matched the
original training movements, intent weights and five baseline outputs.

| Fresh intervention | Replacements detected | False replacement flags |
|---|---:|---:|
| Secret half of pushes |48/48|0|
| Full substitution throughout |96/96|0|
| Three quarters of each impulse |96/96|0|
| Half of each impulse |96/96|0|
| Quarter of each impulse |0/96|0|
| Interleaved self, replacement, block and added tap |24/24|0|
| Self, blocked only, weak motor, extra tap, passive or opposite tap |0/0|0|

Each condition branches from the same three states. Do not count
conditions as independent seeds. Partial tests matched to within
4.45e-16. Opposite taps still caused 12 extra external readings on
the old panel and zero on fresh seeds, with no replacement flags.

Placement mattered. A sensor after both impulses missed all 48 hidden
replacements. Bounded uniform noise of 5 percent full scale preserved
48/48 with no extras. One tick of delay or complete pickup loss made
all 96 genuine self pushes look replaced on each panel. In the hidden
test these two faulty arms got 48 hits plus 48 false flags apiece.

## Interpretation and limits

The simulated proprioceptor measures delivered impulse, not muscle
tension. It samples boundary velocity immediately before and after
actuation at unit mass with gain .73, before the apparatus adds a tap.
This gives ideal separation between drive and outside load even within
one tick. The downstream control samples after both. No blockage flag,
replacement mask, tap time or scoring output goes into either predictor.

Mendel fixes this access. Two copies of the 1712 reader learn from
3000 ticks of spontaneous flexing only, then freeze. Each sees eight
ticks of the same two displacement layers, with either the last command
or the last actuator sample. A supplied coincidence rule reports a
replacement when a command was present, motion fits the command to
within .11, and both the positive delivered-motion prediction error
and the gap between forecasts exceed .11. The predictors learned the
mapping. The rule and sensing anatomy were supplied. The quarter
impulse fell below this detection criterion. We have no evidence the
organ developed a concept of agency or that this sensor exists on BOLT.

The elastic body feeds back to the active volume. Replacement flags
are observations only. No robot, deployment, independent replication
or promotion. Next test an independently delayed load sensor and a
missing-signal control before trusting a replacement report.

## Reproduce

    python -B -m pandora.proprioception --held --out replay.json
    python -B -m unittest pandora.test_proprioception pandora.test_reafference pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare replay.json against fusion/proprioception/held.json. Without
--held the development seed is 11. The evidence includes paired sensor
samples, learned weights, motor events, emissions and scores. 24 tests
passed including separate-process restart during learning and between
a substituted push and its readout. Pandora growth checks passed.
GPT assisted design and code. Execution was local.
