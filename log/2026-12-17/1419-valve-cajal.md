# Which pulse needs the edge?

Lab 217, Cajal, e916f3e55bf6abf97cde2f9e2b88ffc2acce7796.
Lookup branch_valves relay gave no shelf or lesson match. Reuse
[1407](1407-valves.md) links, frozen walks and branch_relay.pair.
For intervenability choose the highest training traffic strict edge
with both ends excitable for all three questions and no ordinary
reverse, breaking ties by coordinates. Choose before scoring.
Predict more second than first losses on reversal. If a cut reproduces
both, lost forward passage suffices. If reversal adds second silences,
check for inhibition returning from the leading pulse. Compare with
the frozen ordinary forward graph under the same edit. Reused 237–260,
gap two, no new training worlds.

## Result

Prediction failed. Of 36,864 weighted pairs, 9,264 traversed the
selected edge. Only those changed classification. The first pulse lost
9,191 correct answers to multiples under either edit. The second lost
9,191 under deletion but only 7,008 under reversal. Both edits reduced
pair successes from 36,113 to 26,922. The fixed ordinary graph matched
strict pulse classifications before and after reversal on every replay.
Changing the valve rule supplied no extra benefit here.

Compared with deletion, restoring only the backward link converted
2,183 second multiples to correct singles across seven boards and 13
to wrong singles. No first classifications changed. Forward reachability
explains pair loss but misses this timing effect. On 238, question AB,
port 0 (128 copies), path positions 18 and 19 are (1,-1,4) and (1,-1,5).
Counting from zero, strict emitted +1 at ticks 18 and 20, deletion at
18,19,20,21 and reversal at 18,19,21. The leader at 19 inhibits the
follower at 20, leaving its later reply intact. Pair scoring hides it.

Run `python -m pandora.valve_cajal` for [counts](../../pandora/results/valves/valve_cajal.json).
Each compressed walk per question costs five paired replays with one
drain tick each. Compare event classes per pulse. No loop calculation.
The assay supplies source walks, inhibition law, question and scoring.
Fixed replay only, selected high traffic edges, repeated inputs, no
claim of independent samples or ongoing learning. Check gap dependence
before generalizing this lead.
