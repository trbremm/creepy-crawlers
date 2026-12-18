# Can two Compass volumes share a body?

Start at 7905ae19b. Lookup found no paired motor arbiter. The
[local consequence study](../2026-12-11/2154-bolt-local-consequence-traces-and-memory.md)
suggested separate experience and a swap. L208 calls for checking what
actually moves. Reuse the [Compass arena](2203-chronos-compass.md),
the [Escher return](2235-compass-dialogue.md) and a Voice lattice.
These are synthetic siblings. No private histories or physical checkpoints
were loaded. Neither live controller was restarted or switched.

## What is supplied

Two independent Compass volumes practise on the Yin and Yang response
profiles respectively. Each gets the same packets from one body thereafter.
Each keeps its own curved memory, six ears, inquiry sheet and expressive
organ. The motor spin signs are opposed by construction. This does not
establish real hemispheric specialization. No peer relay or panel reward
is present in these trials.

The inquiry clock pauses before spending. A five by five by seven elastic
sheet receives the two proposals on opposite faces. After four substeps,
the middle reads three competing displacements for ask, reuse and wait.
Both brains commit that result. If it is ask, they submit continuous
heading vectors on two more channels. The same geometry combines them.
At this early read the bridge is approximately a weighted sum.

Each half retains its intended heading for credit. Its gain moves toward
one plus the signed projection of net travel on its own proposal, divided
by at least six centimetres or the distance travelled, whichever is larger.
This is a supplied local learning rule. Both halves observe one outcome.
There is no way here to know what either would have achieved alone.

## Predictions and interventions

I expected movement feedback to let influence pass between halves. One
side winning every dispute after a physical swap would instead implicate
the wiring. The first run had 30 disagreements. The Yin-practised half
won all 30, and took them with it when moved to the opposite face.

After observing that failure I added one intervention. On each eligible
decision, keep 85 percent of the previous unfulfilled pressure plus any
positive excess over the chosen port. Clear the port when it is expressed.
There is no turn counter or alternating grant. In the first Yin world,
the next roll moved from frame 126 to frame 20. This is a development
result. The change was made after inspecting that case.

On that roll the two proposals differed by 177.59 degrees. Equal unit
vectors then leave just over two percent of full magnitude on average.
The motor decoder still requests a full pulse along the surviving bearing.
This is a weakness. It discards the strength of agreement. A future test
could expose the resultant strength to both brains for another round.

On Yin seed 71, giving both halves the first practice history while
keeping opposite spins erased all disputes about whether to roll.
Keeping the two practice histories but matching the spin produced
16 disputes, split 15 to 1. This separates a difference in inquiry
from a difference in steering on this one trajectory. Swapping the
two halves with the trace enabled reversed the tally from 28 to 1
to 1 to 28 and retained five rolls.

Before adding the trace, the Yin-practised half won 262 of 270 disputes.
The pair rolled 30 times. Giving each channel equal gain at decision
time would have changed zero inquiry votes in that baseline.
With the trace enabled across all six worlds the Yang-practised half
won 32 of 243 disputes. In 19 decisions, reading the middle plane again
without the residual at that instant changed the result. Replacing
adaptive gains with equal gains at that instant changed only one vote.
The six trials produced 50 rolls. These are repeated decisions in
six trajectories, not independent samples. More rolls can mean more
recoil or wasted movement. This gives no navigation score.

## Reproduce

    python -B -m pandora.hemispheres
    python -B -m pandora.hemispheres --rebid
    python -B -m pandora.hemispheres --separate
    python -B -m unittest pandora.test_hemispheres pandora.test_compass pandora.test_chronos_confluence

All trials have 450 packets, a continuous planar arena, real SDK angle
quantization and timing jitter. The paired checkpoint test restarts in a
fresh process mid-roll. The study has one ear geometry and three noise
seeds per body. The arms are adaptive, fixed equal gains, a side swap and
two copies of the first half. The follow-up separates the practice and
spin differences in one world. There is no density or hardware verdict.

Compare the [first runs](../../pandora/results/hemispheres.jsonl),
[fading trace](../../pandora/results/hemispheres-rebid.jsonl) and
[separate interventions](../../pandora/results/hemispheres-separate.jsonl).
This is an [exploratory lead](../../debt/pool/2026-12-18-a-fading-trace-lets-a-second-compass-hemisphere.md).
