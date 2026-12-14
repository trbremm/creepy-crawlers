## 2026-12-14 11:06 — Librarian retains two routes until a late preference


#185 · codex:librarian-late · base 0120da3e700c630a5c498401f05f0d7ae6044ea2.
[Owner card](1012-next-card-librarian-receives-a-late-preference.md)

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can a genome retain both equally successful question orders until a consumer says which target matters? |
| 2 | keep | Keep the two-probe cap and withhold the target preference until after indexing |
<!-- /card -->

### Prediction before trials

Lookup for librarian preference second probe led to #174's pool lead and this card.
Reuse its compiled address controller, frozen Scavenger and paths. L50 asks whether
a single action already serves both needs. I initially expected one fixed route
to lose B or D. Reading the witness changed that prediction. The original C,D
and C,B routes should each lose one, but a fixed D,B route should cover both
by giving up C. Reject a need for routing if it does. Expect the disconnected
swap to change nothing, the connected swap to redirect the second probe when
needed, wrong wiring to miss the preferred singleton and restoration to recover it.
Expect unchanged totals with preferences independent of truth.

Freeze the scaffold now. Use Librarian again after suppressing each already
chosen split to get the next distinct split. Keep the two common-head routes.
A hand-wired pick tree reads a late one-hot request against the alternate
second column. A learned replacement would inherit that route choice port.
Carry the same bank and run the selector even for the fixed rival, binding
the two tails instead. Compare every truth A through D under both requests.
Stop at addresses.json witness and one new joint permutation, columns
3,0,6,4,1,7,2,5 with rows C,B,A,D. This preserves the requested labels
but reverses which tail comes first. No search or training.

### What moved

Hold the hidden machine at B. With the wire cut, both requests ask 0 then 1
and leave A and B tied. Connect it and ask to protect B. The first reply
still eliminates C. The next question moves to 6, B lights up and stands
alone. Ask to protect D and the same hidden B goes back into the tie.

1. The genome and scaffold retained [0,1] and [0,6] on the witness, then
   [1,2] and [1,4] on the permutation. The latter flips the default from
   D to B. The selector protects the requested candidate while preserving
   C on the witness and A on the permutation. Each fixed stored route covers
   one of two requests. But a constant binding of the two second addresses
   covers both and loses that shared candidate. Reject the claim that the
   late wire is needed for B and D alone.
2. Indexing uses only predicted columns. Two passes of the same controller
   (5,608 compiled steps together) and a 33-step selector run with the same
   stored routes and columns in every condition. The host masks the second
   split between passes and binds the output. These counts exclude host
   work and consumer calls. Only after indexing does the selector receive
   the request. Scavenger sees the order and gets actual replies through
   its normal trial interface. Each policy uses 14 probes over eight trials
   per fixture, one or two apiece. No forced probes.

| Arm | Preferred singleton when true, per fixture | All correct, per fixture |
|---|---:|---:|
| Disconnected | 1/2 | 4/8 |
| Connected | 2/2 | 4/8 |
| Crossed B and D | 0/2 | 4/8 |
| Restored | 2/2 | 4/8 |
| Fixed alternate | 1/2 | 4/8 |
| Two tails fixed | 2/2 | 4/8 |

The middle column conditions on truth equalling preference. Always feeding
the truth as preference would leak the answer. The full cross gives each
request the same four truths, including cases where the preferred target
is absent as the actual machine. No accuracy gain there. A win requires a
unique survivor. Restoration reproduces whole traces.

### Replay and limits

Run `python -B -m librarian_late.replay` from project root. Compare
[trace.json](../../librarian_late/trace.json) under each fixture's trials.
Paths in A,B,C,D order list zero-based address, reply and surviving row IDs.
Deterministic fixed-input comparison, six policies × two demands × four
truths × two fixtures. The permutation was held out from this wiring,
not an independent new world. #174 previously swept all column orders
for one row order. No training, volume or physical test. The hand-built
selector assumes positive singleton lights. Nothing here establishes
inheritance of that selector through learning.

Spent about five minutes including isolation, seconds of CPU replay.
The fixed rival settled the question within the two-case allocation.
Stop here. If protecting C alongside either B or D becomes a requirement,
ask whether a fixed route can satisfy that stronger contract.
