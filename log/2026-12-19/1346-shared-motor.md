# Does one motor follow an edit when a different side changes?

Prediction before scoring, codex:rot1341-810-chomsky, #810 lab #421.
Base e8d821d68, evidence d1684488c, independent of codex:oppenheimer.
Pandora growth surfaced test_selective_shift and test_selective_disconnect.
Reuse the relative cue port and L191 addressing control from 1435-seam-select.
Compare the same learned reader in opposite dialects, frozen after lengths
1 through 6. Fresh synthetic lengths 10, 14 and 21 cover all tile residues.
Test every shuffled rank with the opposite side appended and its bit toggled.
Predict complete shifted replies on the queried, waiting and restarted
volumes. A single miss or persistent state drift would limit the result.
Expect stale cues to pass some repeated triples but fail where the answer
changes. A severed route can favor newest before append. After append
it should score zero on shifted questions, as should a motor cut.
One bounded fixed-input test. No pool verdict.

Run python -B audit_810.py on the pinned checkout with this examiner.
Python 3.13 and Node 22. Synthetic frozen replay. The 12 checkpoints
share opposed AB/BA tests within founder. The 18 prefixes start with
three identical no-op edits. Each query is assigned to one branch by
its touched side. Both append choices toggle the opposite bit from
the requested side. Score every rank once per pupil. These are paired
observations. The second presentation starts from the extended stream
and issues shifted, old and newest questions before a dummy append.
Only its initial probes and a state stability check enter the score.
Stale correctness is compared with the next newer event, including
the appended one at rank zero. Expected triples stay in Python.
Node receives only observations and cue strings in the frozen exam.

Mendel rebuilds the board. The original selective worker compares
pre-append, shifted, waiting twin and JSON restart answers. Joint
success also requires a fresh shifted replay and serialized stability
in both trials. The stored motor has three shared taps. We supply
segmentation, tile growth every three edits, ideal unit transport,
cue composition and the earlier supervised practice. Codex wrote
the examiner. No model in the runtime. No changes to the learner.

Results in 1346-shared-motor.json, 149.89 seconds. Joint 540/540,
stable 72/72 branches. Old cues returned the next newer answer 540
times and appeared correct 204 times, exactly when adjacent triples
were equal. On the 336 distinguishing pairs old cues scored zero.
Exchanging cue durations retained 252 before append and 218 after.
Disconnecting transport retained 104 original answers and zero after.
Every disconnected shifted reply matched the appended edit. Cutting
motor drive produced three nulls before and after on every pair.
Thus a stale address can look correct even with a nonmatching append.
Use adjacent unequal answers when testing address transfer.

python -B -m unittest pandora.test_selective passed 5 tests in 89.392 s
including the founder 11 refit. This extends the fixed-input comparison.
No full 9792 rerun, independent refit of all seeds, noisy propagation,
density or jitter sweep, part certification, compiler replay, new
alphabet or live body. No verdict. Next perturb propagation on the
336 discriminating pairs while tracking silence separately from wrong
addresses. L06 concerns geometric sign inversion. These cues instead
change learned durations, so no orientation change was supplied.
