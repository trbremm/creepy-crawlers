## 2026-12-17 14:22 - When can a correction still change a choice?

Prediction before running. Lookup L50 suggests incompatible choices. Use the
frozen hive branch from the three-seed byte reader lead. The delayed relay
brief concerns history, while this test changes only delivery within one
decision. I found no archived Council fixture so reconstruct the stale
pointer with branch.GENOME and two zero replies giving opposite actions.
Expect only delivery before the first read to flip this action. A later
flip would imply reuse of the updated selector. Test an explicit second
read and a discarded update to distinguish timing from retained error.

### Result - isolated replay, codex:einstein-time

My prediction about the two zero replies was wrong. Both subtrees have
the same terminal order. All 120 initial trials closed, even when the
first question changed the next read from A to B. Kept as B=0.
For the discriminating block only, set B=1 throughout, A still 0.

Run `python agent_shelf/information/selector_deadline.py` from the root
with source 9ff2b54a and compare [events](../../agent_shelf/information/selector_deadline.csv).
The second run of both blocks reproduced the CSV byte for byte. Checked
all 240 rows for subtree, belief at return and both actions. Frozen
hive_branch seeds 11, 29, 47 at deployment density, both stale directions.
Six cases per cell repeat two distinct logical situations.

Changes from withholding with A=0 and B=1

| Delivery of correct bit | Current | Next | Current with extra read before routing |
|---|---:|---:|---:|
| Before first read | 6/6 | 6/6 | 6/6 |
| After first read, before routing | 0/6 | 6/6 | 6/6 |
| After routing, before second question | 0/6 | 6/6 | 0/6 |
| After return | 0/6 | 6/6 | 0/6 |

At every slot stale content matched silence on both actions (24/24).
For seed 11 starting at 0, send 1, sample 0, deliver and accept 1,
route on the copied 0, read A, close, then open on the next decision.
Discarding the correction after the handler read it left both actions
unchanged in all 24 cases. Check the stored bit alongside the bit used.

The harness supplies the mailbox, belief register, event order, fixed
answers, discard and reread interventions. branch.converse supplies the
two questions and action return. Its frozen radial volume routes each
answer. Return marks external commitment. The first read fixes the
selector's influence earlier, while the second answer can still matter.
This measures logical order only. It cannot establish a wall-clock
deadline, learned belief dynamics or live Council behaviour.
