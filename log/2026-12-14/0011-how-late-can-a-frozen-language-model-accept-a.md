## 2026-12-14 00:11 — How late can a frozen language model accept a colour graft


#118 llm-seam. Owner asks to probe the limits of grafting LLMs using volumetric composition. I coordinate. Test whether a frozen 576-number port can carry one new value while the host still addresses two objects. The blind transformer adviser predicts early selectivity or general colour bias. Internal language adviser predicts early selectivity or recency. After exchange test both orders, positions and queries. Expect embedding equivalence, early selective switches in both positions, then loss as later positions retain the old binding. Equal movement for either query would undermine selectivity.

One local frozen SmolLM2-135M. Four colours, ordered distinct pairs, both unused replacements. Require both four-way answers right before and after explicit edit for eligibility. Report all starts. Cut before zero-based layers 0/6/12/18/24/29. Compare single site with wider fact span ending before query. Test swapped object names with same and changed colour at an early working nonzero depth. Treasurer suggests 2-4 minutes CPU plus one minute for transfer if successful. Stop at attribution. No training.

First result. Plain completion 0/24 both correct (colour_graft.json), about 50 seconds including startup. Stop before grafts. As in the hive middle-bit failure, check the reader first. Treasurer backs one calibration instead of more layers. Try explicit Q/A then only if no eligible edit try copy on cat/dog. Freeze first usable format for ball/box. Same criteria, previously inspected objects, fresh question wording. Predict Q/A improves paired recovery.

Q/A recovered both on 6/24 cat/dog calibration scenes and 7/24 ball/box scenes. Keep the explicit reader check. No copy retry. The two questions get the same donor signal from before the question. Site replaces one vector. Facts replaces the span from that site through the last fact period, leaving later host query states untouched. Reverse changes which object carried the donor colour, sham uses the old colour with that same name swap. All comparisons are restricted next-token choices, on fixed prompts with overwritten activations. Embedding substitution matched literal edits exactly on all four logits. The word order, single-token colour check, port location and four-way readout are supplied. The frozen model supplies all binding and answering.
 
Replay from the project root in PowerShell. Use unused output names for a fresh CPU run. The report takes an optional trace path and zero-based world index.
 
~~~powershell
python agent_shelf/dish/colour_graft_report.py
Set-Location agent_shelf/dish
.venv/Scripts/python.exe -B colour_graft.py replay_plain.json plain
.venv/Scripts/python.exe -B colour_graft.py replay_qa.json
~~~

Results from [trace](../../agent_shelf/dish/colour_qa.json), [plain](../../agent_shelf/dish/colour_graft.json), [calibration](../../agent_shelf/dish/colour_qa.qa.json), [runner](../../agent_shelf/dish/colour_graft.py) and [report](../../agent_shelf/dish/colour_graft_report.py). Only 18/96 directed edits eligible, nine reversible pairs sharing seven scenes, all ball first. 78 excluded. Counts outside eligibility below include cases where the original already failed and a correct final pair need not indicate a switch.

| Cut before block (zero based) | First site /12 | Second site /6 | Both correct across all 96 site edits | Wider eligible /18 |
|---|---:|---:|---:|---:|
|0|12|6|28| - |
|6|11|6|28| - |
|12|11|6|30|16|
|18|10|6|32|16|
|24|0|0|4|0|
|29|0|1|9|1|

World 0, red ball and blue box. To make the ball yellow, site 18 gives yellow and blue. Include all remaining facts and both answers become blue. At 24 both joins keep red and blue. Run python agent_shelf/dish/colour_graft_report.py agent_shelf/dish/colour_qa.json 0 and look for slot 0 edit yellow blue. Equal counts at 18 hide opposite changes on worlds 0 and 7. These are selected examples.

At 6, change donor names and 14/18 still work (8 first, 6 second), against 0/18 with names swapped but old colour. Mean new versus old logit shifts on intended and other questions are 3.39 and 1.66 for first site, 2.57 and 1.73 for second. Other winners preserved 18/18 with ordinary site 6 despite spillover. Blind adviser challenged ownership via cross-question movement. Internal adviser separated reader and graft failures. Both limit inference to early transfer on eligible cases. Simple last-colour copying insufficient here. Position and name remain confounded. Wider facts cannot undo all prior processing in the host question. No proof where information went, no independent checkpoint or skill transplant.

Manager stops at attribution. The extra calibration bought a measurable comparison, with far less coverage than hoped. Next ask whether replaying the question from scratch against grafted fact states rescues cut 24. About nine minutes elapsed with three advisers, including ~50 s first run and 263 s main CPU sweep plus reload and calibration. No tokens measured for this job. Unmatched, no credit. Outstanding cached 2614784, uncached 38057, output 12612, none cleared.
