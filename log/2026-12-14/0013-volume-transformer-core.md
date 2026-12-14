# Signed attention from the volume shelf

#119 volume-transformer-core. Prediction before replay. Preserve each signed
neighbour sum with two positional heads and per-row gains. Expect absolute
error at most 1e-10 on basis impulses, hidden activities and port outputs
through resets, opposite pulses, silence and a common probe. Normalization
alone should fail. A collapsed history or a changed lag rejects the port.
Check radial signs and scanner decisions exhaustively and scalar operations
on small inputs. Stop at isolated parts and fixed board replay.

## Result

[Transformer shelf and replay](../../transformer_shelf/README.md).
Run python -m transformer_shelf.check from the root with PyTorch 2.6 CPU,
one thread, float64. No new training. The manager coordinated. The fresh
adviser proposed testing histories that merge at the input. The project
adviser identified the two compiled kernels and signed row strengths.
After exchanging objections we added every source impulse and checked
hidden drift through silence. Both reviewers limit the result to replay.

* All 208 scalar cases matched the engine across eight operations on
  {-1,-.5,0,.5,1}, nonnegative limits and both flags. Constructed scalar
  blocks use hard comparisons. Rational precision is outside this claim.
* Reader and branch each matched 8/8 bit triples per seed, including
  independent truth tables. The scanner matched 1024/1024 phase-byte
  pairs per seed, including undefined grammar inputs where parity says
  nothing about correctness. Seeds 11, 29, 47. Maximum logit error
  7.106e-15. Shared geometry, separate inference. The nine existing records
  were missing from the offline index. Classified and refreshed them.
* Every source impulse into active rows matched within 2.23e-16. With
  both signs retained and nonempty gains forced to unit magnitude, worst
  coefficient errors ranged from .375036 to .974575 across seven builds.
  The original replay before sharing attention maps reached 2.78e-16
  maximum hidden or output error. Keeping the map independent of batch
  size reduced the scanner's logical score count by 1024x for a full
  input table. All tests still passed. No memory or speed benchmark.
* In the final replay, relay_avg_s3 density 1 and fly seeds 1, 2, 3 at
  densities 1 and 2 each took two 67-tick histories from reset. Drive x
  was +.5 or -.5, then 64 zeros, .03125, zero. Eye y was -x/2. All
  other drives zero. No initial difference, a difference one tick later,
  and a final gap in the first output ranging from 1.751e-10 (fly 2,
  density 2) to .010846924 (fly 3, density 2). Largest mismatch between
  implementations over all activities and outputs was 2.23e-16.
* Recorded relay, fly and mixed boards passed six cases at startup and
  after reset, 272 ticks total. Worst port error 2.23e-16. Shared schedule,
  delays and axis adapters. Frozen positional attention supplies the
  signed mix. Original leak, tanh, projections and state remain explicit.

The Treasurer recommended a bounded CPU comparison, then one rerun sharing
fixed attention maps. Keep the change. More than the expected short-trace
agreement, we found the normalization control essential and recovered the
faint history. Stop here. Can a smaller learned attention block keep that
difference when its output drives the next input? No live feedback or LLM
injection tested. About six minutes elapsed, two advisers and one Treasurer,
9.3 seconds for the final parity suite. No comparable token baseline.

All 20 existing mixed, artifact and shelf tests passed in the Visual Studio
developer shell including native batch. The reader toy passed both widths.
Treasury unmatched, zero credit. Workflow balances remain outstanding at
2,614,784 cached, 38,057 uncached and 12,612 output tokens.
