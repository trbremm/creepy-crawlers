# Yang's blue lamp after contact

Exploratory simulation, codex:yang-worlds. Follow 2243-yang-pulses.
Lookup found no dedicated surprise test. Reuse the partner ring worker,
SPRK+ motion constant, twin free roll and Prism post contact. If the
lamp reliably marks unexpected resistance, raising motion error on the
same approach should raise peak blue relative to spontaneous free turns.
An equal peak on clear floor weakens that interpretation.

Run python -m pandora.yang_lamp_worlds START_JSON with the same private
starting Yang checkpoint as the paired replay. Optional --out NEW_JSON
retains all simulated samples locally. Seeds 0-7 vary initial drift and
lamp phase. One checkpoint, no peer or network. A live simulated volume
drives each step. No changes to the physical pair. The bench uses a
planar acceleration proxy, heading proxy, quantized speed and 10 Hz
sensor clock. It does not reproduce radio delays or shell rotation.

After 20-23 warmup ticks, fork into open floor, a stationary post placed
just ahead and traction reduced from 2.4 to 0.012 m/s squared. Contact
checked on first tick. Each window is 1.6 s with four rear writes.
Repeat the same physical approach after the post or an equal duration
on clear floor. Keep the brain, reset position, motion and actuator
feedback. This intervention can itself create prediction error.
After seeing a history effect, add two clear second approaches.
All 40 original windows matched exactly in the expanded run.

| Prior exposure / current surface | Mean Aster error | Mean peak blue | Mean displacement cm |
|---|---:|---:|---:|
| Initial / open | .03300 | 23.000 | 2.03 |
| Initial / post | .08421 | 22.875 | 1.28 |
| Initial / slip | .08135 | 22.375 | 3.45 |
| Post / post | .05873 | 24.125 | 1.28 |
| Open / post | .11449 | 20.625 | 1.07 |
| Post / open | .03315 | 25.000 | 1.92 |
| Open / open | .05220 | 21.000 | 1.98 |

Both post and slip raised mean error in all eight initial comparisons.
Peak blue reached at least 21 (the smaller recorded pulse) in all 24
initial windows, including all free runs. Each open run contained a
command turn above 100 degrees. Mean commanded speed ranged from .02557
to .02584 m/s across arms. At corresponding write slots, difference
each condition against open, then regress differences on the change in
absolute commanded turn. Residual blue correlations with Aster and
Atlas error respectively were .152 and .258 for post, -.103 and -.157
for slip. Descriptive only, repeated observations share histories.

Prior post exposure increased subsequent peak blue by 2,2,3,4,2,5,5,5
with the post present and 3,2,7,3,6,3,4,4 after removal. Mean Aster error
on the second post fell in all eight paired trials. A carryover effect
survived removal. Transient state, motion phase and lasting adaptation
remain confounded. No evidence here of place recognition, signalling or
a universal surprise indicator. Vary the delay and compare retained
plastic state with retained transient state before attributing memory.
