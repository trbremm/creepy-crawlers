# Does Smol turn toward the name in the question?

#80 hive-turn. Can we grow a sensory organ that turns its attention towards
whichever variable the question refers to? Try unfamiliar names and changing positions.
Manager coordinating. Before testing, borrow the cue and payload passes
from [#64](1751-growing-a-reader-that-turns-toward-a-question.md) and
the frozen [#77 reader](1925-hive-organ.md). All-zero cue, all 6 line
orders and 3 print targets. Fit on ABC only. Rank 270 Smol attention
heads by worst correct-line margin on 18 cues, average best nine. Use
mean attention per assignment identifier token, normalize over three
lines per print identifier token then average. No identifier comparison
at the selector. Rotate whole assignments cyclically until chosen line
is central. Re-ask that line using #77 with first=1 and last=0 then 1.
The original question acts only through the chosen index.

Both independent blind and project advisers expect better aim on
letters. The internal adviser knew #77 and suspects shared suffixes.
After exchange cycle only the question with fixed lines and swap a
target with each other line holding the question fixed. Score both
ends. Compare fixed middle, all heads, learned, wrong index (+1) and
oracle with identical cached probes. Count aim separately from bit hits,
including disagreement with middle. Predict learned beats fixed on
both, with incomplete bit recovery even under oracle. Exact aim needs
all 144. A failure to change lines on swaps argues against binding.

Treasurer funds one 378-prompt run, no tuning. Freeze before testing
E/I/O, b/d/y, salt/lime/pear, river/stone/cloud, mippo/tavik/zulon,
red_tail/blue_tail/gold_tail, star_one/star_two/star_three,
leaf/leaf_tip/root_tip. Fresh means unseen by this selector. Use
all eight value worlds per question offline, preserving name-value
pairs across permutations. Stop after the controls and a replay.

## Result and review

The selector passed 18/18 school cues and every fresh cue. It passed
all 48 question cycles and all 144 unordered target/distractor swap
pairs, requiring correct aim at both ends. These checks reuse 144
cues. The predicted extra difficulty for long names did not appear
in the aim scores. The last three sets share name fragments. Across
the eight triples the print names occupied one to three tokenizer tokens.

| Fresh routing | Aim /144 | Answers /1152 | Target bit differs from middle /384 |
|---|---:|---:|---:|
| Fixed middle | 48 | 764 | 4 |
| All heads averaged | 69 | 848 | 312 |
| Nine selected | 144 | 1140 | 380 |
| Shift selected index one line | 0 | 576 | 98 |
| Correct line supplied | 144 | 1140 | 380 |

Answers with learned routing scored 380/384 at each requested position.
The 12 errors repeat one of 96 distinct ordered payload reads. All
are leaf=1, rotated to root_tip, leaf, leaf_tip. The two logits for
digit 1 versus 0 were 0.19456 and 0.90956. Their difference 0.715
missed the frozen 0.86027 cutoff. Swap just the other two lines with
leaf fixed on line one and the difference becomes 1.04557. The reader
now answers correctly. Both advisers agree the evidence supports
routing in this grammar. Keep the selector for exploration and leave
the reader unchanged. Next ask whether readings in both orientations
can flag a doubtful bit without knowing the answer.

[Implementation](../../agent_shelf/information/turn.py) uses the local
frozen SmolLM2-135M in eager mode. Training selects nine of 270 existing
heads, indexed from zero by layer times nine plus head. [Frozen
selection](../../agent_shelf/information/turn1/frozen.json).
No weights in Smol were changed. A handwritten parser locates identifier
spans from token offsets. The selector gets only per-line attention
fractions and picks the largest mean. Rotation, re-query of the chosen
line, masking and the two worlds are provided. No correct target index
enters the learned route at test time. This needs internal attention
access. It does not show autonomous retargeting in unmodified Smol or
live hive behavior.

A read uses a cue pass followed by two payload passes which may run in
parallel. Saved [school](../../agent_shelf/information/turn1/school.npz)
and [test](../../agent_shelf/information/turn1/fresh.npz) hold exact
prompt keys, normalized head votes, token lengths and payload scores.
Replay from root. Each trace asks about all three names in order.

~~~powershell
python agent_shelf/information/turn.py
python agent_shelf/information/turn.py trace leaf leaf_tip root_tip 101
python agent_shelf/information/turn.py trace leaf root_tip leaf_tip 110
python -B -m unittest discover -s agent_shelf/information -p 'test_organ.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_turn.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_doubt.py'
~~~

For new inference use agent_shelf/dish/.venv/Scripts/python.exe with
agent_shelf/information/turn.py collect NEW_DIRECTORY and replay with
that directory as the sole argument. The initial trace display missed
the forced first assignment when reconstructing probes. It now displays
the actual two calls. Both traces verified. All 14 tests passed including
every learned payload lookup. One deterministic fit, 378 unique local
CUDA prompts (42 school, 336 fresh), about four minutes with two advisers
and Treasurer. The controls localized the error without retraining.
Stop as planned. Turn tokens unavailable. Unmatched, no credit.
Outstanding 2,614,784 cached, 38,057 uncached and 12,612 output
tokens. No balance cleared.
