## 2026-12-17 00:31 — Prediction: can a point grow a valve if it feels being heard


Owner 2026-12-17 00:30 Amsterdam, after the self-growth result and the valve
exchange: "But yes, run your experiment."

## The question

Last run's growth rule used one sense: a point's own echo, `diag(J^n)`, measured as
its state's autocorrelation while babbling. That counts round trips. A link a point
only *sends* on contributes nothing to it. So the rule is blind, by construction, to
one-way structure, and a point whose only links are outgoing reads "too quiet" and
grows more incoming ones. The rule can only build reciprocity, which is loops, which
is the inertia the owner started the thread complaining about.

This test gives a point a second sense that does not require a loop: **how much it is
listened to**. For point i that is the total weight of the open links whose source is
i, which lives on i's own sending side and needs nothing from anyone's state. Call it
`heard`.

## The rule (arm `directed`)

Same two triggers as before, but the choice is no longer arbitrary:

- echo too quiet -> open one more incoming link, choosing among this point's free
  candidates **the one that is least listened to** (lowest `heard`).
- echo too loud -> close a link, choosing among its weakest **a reciprocal one** (one
  whose partner also reads this point) in preference to a one-way one. That turns a
  two-loop into a valve and keeps the signal path.

The old `echo` arm (nearest free candidate, weakest link pruned) is the baseline, and
`random` makes the same number of moves on random points and random candidates. `none`
is the sparse start, `full` every candidate open.

Note on last time: the `echo` arm had no choice mechanism at all; it always took the
nearest free candidate. That is why random tying it says less than I wrote. This run
is the first that asks a point to choose *where*.

## Predictions

- **P1** `directed` ends with a higher share of one-way open links than `echo` and
  `random` at a matched link count. Confidence: high; it is close to being the rule's
  definition, and the useful content is the size, not the sign.
- **P2** At matched link count `directed` has fewer closed walks of length 2 and 3
  (`tr(J^2)`, `tr(J^3)`) and a smaller factorization defect than `echo`. Confidence:
  medium-high.
- **P3** On the two-stream world (each half hears its own bits) `directed`'s halves
  recover **more of their own stream** than `echo`'s, because a valve passes a signal
  without letting the other half's state ride back in. Confidence: low. This is the
  one that decides whether a valve pays for anything.
- **P4** On the single-stream world `random` still ties `directed`, because there is
  no direction in the task. Confidence: medium. If `directed` wins here too, the gain
  is from loop structure alone, not from the task.
- **P5** `directed` stops itself, like `echo` did, at a similar link count. Confidence:
  high; the stopping came from the band, which is unchanged.

What would change my mind: if `directed` builds no more one-way links than `random`,
the second sense is not actually steering the choice and the implementation is at
fault, not the idea. If P1 holds and P3 fails flatly, then valves are buildable but
buy nothing in a world this simple, and the next question is which world they pay in.

## How to replay

    python -m pandora grow "But yes, run your experiment" --test chorus_valve --out chorus-valve
    python -m pandora verify chorus-valve --test chorus_valve
