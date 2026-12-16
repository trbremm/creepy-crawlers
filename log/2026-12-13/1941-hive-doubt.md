# Does a second orientation tell the hive when to doubt a read?

#84 hive-doubt. Could the organ sense its own uncertainty by looking at
the same variable from different orientations? Use [#80 leaf](1932-hive-turn.md)
only as motivation. Following mirrored prediction (local note 2312-mirrored-prediction-cancels-input-but-global.md),
predict an unchanged bit under a turn. Following [BOLT trust](1721-growing-listening-loops-that-earn-trust.md),
test whether that mismatch is informative about a particular failure.
A shared cause could fool both views. This is a fixed sensory experiment.

Before inference, manager coordinating. Blind adviser expects some
large-margin misses, project adviser expects shared bias. Freeze aim
once. Keep first=1, last swept as before. Exchange the two flanking
assignments before applying those clamps. Predict first-read risk is
higher when bits disagree, but do not prefer a second view unless it
catches more errors than rejecting the same number of smallest absolute
first margins from 0.8602743. Break cutoff ties fractionally. Compare
again with order reversed. Duplicating cached reads cannot flag anything.

Primary reader test uses the correct selected line once for each name
and bit, in listed order rotated cyclically to middle (96 pairs). Report
both-wrong and group counts. Separate real frozen aim and forced next
line for all six orders and all values, counting repeated calls as replay.
Scoring both orientations first guarantees 50% errors on disagreement
for binary reads with the same target. Do not treat this as independent
evidence. First eight groups use distinct names, next eight share parts.
Treasurer funds one 16 x 42 local batch with existing frozen parts.
Stop after matched controls, even with few errors. No tuning.
~~~python
GROUPS = [tuple(s.split("/")) for s in (
    "copper/silk/wood peach/plum/grape bell/horn/drum pebble/dune/moss "
    "sparrow/otter/ant black/white/pink frobin/velka/nuzim orbit/quartz/pollen "
    "bud/bud_end/stem_end port/port_in/port_out value_a/value_b/value_c "
    "hill/hilltop/top tile/tile_1/tile_2 right_arm/left_arm/arm "
    "code/codeword/word pin/pine/pinecone").split()]
~~~

The original log excerpt omitted the last line. All 16 triples were in
the collector before inference.

## Results and decision

Old leaf triggered the warning. On the old eight triples only one of
48 paired reads differed. On the new 16, 72 pairs were both right,
11 both wrong, 8 wrong then right and 5 right then wrong. The 13
warnings span nine triples and silent errors span six. All three warnings
in the distinct-name half caught first errors. Five of ten in the
overlapping half did. Names vary in other ways too.

| First view | Wrong on disagreement | Wrong on agreement | Errors left after withholding 13 closest to cutoff |
|---|---:|---:|---:|
| Listed | 8/13 | 11/83 | 13/83 |
| Reversed | 5/13 | 11/83 | 10/83 |

Listed views disagreed on pollen=1 despite a first signed margin of
−0.347, far enough to pass the margin screen. The other margin was
+0.054. Both views missed drum=1 with margins −0.271 and −0.239.
At matched coverage the winner depends on orientation. Sorting all
margins is an offline comparison, not a deployed threshold.

The full [replay](../../agent_shelf/information/doubt.py) uses the frozen
nine-head selector once and #77 twice, 5 model prompts instead of 3
per uncached decision. The 2,304 cases reuse 288 cues and 384 payload
prompts. Aim missed 9 cues across bud, hill and pine groups. Of 440
first errors, 158 triggered warnings among 312 flags. Of 282 silent
errors, 22 came with a wrong aim. Shift the chosen index one slot in
both views and 282/288 aims miss, 1,136 answers fail and 154 of those
trigger warnings among 316 flags. This perturbation can also fix an
incorrect aim. Both reads can inspect hilltop when asked about hill.
Agreement on a shared mistake is the important boundary here.

Both advisers support a warning about sensitivity to order. Keep the
diagnostic. No general confidence gate or preference over single margin.
The warning compares outputs by hand, no learned feeling, calibration,
adaptive trust or bodily feedback. A useful next test would ask the
selector again after reordering the cue and check name continuity before
both reads commit to one line. Stop as planned.

Replay from root, with the original name-value bindings listed in order.

~~~powershell
python agent_shelf/information/doubt.py
python agent_shelf/information/doubt.py trace orbit quartz pollen 001 pollen
python agent_shelf/information/doubt.py trace bell horn drum 001 drum
python agent_shelf/information/doubt.py trace hilltop hill top 010 hill
python -B -m unittest discover -s agent_shelf/information -p 'test_organ.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_turn.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_doubt.py'
~~~

[Saved responses](../../agent_shelf/information/doubt1/fresh.npz).
For recollection use agent_shelf/dish/.venv/Scripts/python.exe with
agent_shelf/information/doubt.py collect NEW_DIRECTORY then replay
with that directory as sole argument. Added fresh-only collection to
turn.py. No refit or parameter changes. One frozen model, 672 local
prompts, about four minutes including manager, two advisers and Treasurer.
18 tests passed after correcting a test import reference. The batch
identified a shared blind spot and the cheaper control changed the
recommendation. Turn tokens unavailable. Unmatched, no credit.
Outstanding 2,614,784 cached, 38,057 uncached and 12,612 output tokens,
none cleared.
