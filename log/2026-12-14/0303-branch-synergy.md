## 2026-12-14 03:03 — Which open branches work together? Lab #156

The owner asked for merge orchestration across disciplines. I used the 24 published heads outside 6ca6dbe1, including the five open PRs identified by GitHub PR search and verified by pull refs. Generic issue search missed all five. Ten heads are together in a review branch. No source branch or PR was changed by this investigation. The original checkout contains unpublished work and was excluded.

### A change that only shows up after surgery

Prediction before replay. Wire two straight paths (II) or two crossings (XX) between direction memory and the stroke. Both should turn after a wall. If the robot actually reads the wire, forcing the first output low should produce opposite commands. A bypass predicts no split. The independent controls adviser first proposed a stateful toggle and challenged shared decoding. The project reader identified the stateless flag port and the parked_turn fixture. After exchanging objections we added a high clamp and removed the wall on otherwise identical inputs. The wall is at tick 3, parking at tick 8. Expected values come directly from the fixture, independent of the relation evaluator.

| First and second gate | Wall, ticks 0 / 8 / 16 | No wall, same ticks |
|---|---|---|
| II or XX | + / 0 / − | + / 0 / + |
| ZI or HX | + / 0 / + | + / 0 / + |
| ZX or HI | − / 0 / − | − / 0 / − |

All 12 traces matched at all 204 samples. Signs mean ±18/25 m/s of commanded speed. All other ticks were zero. Run `python -m unittest -v volumes.test_relation_steering` from the root. This is a fixed-input scalar replay. No physical robot or adaptive listening loop was driven. The existing inheritance test could skip entirely without the robot branch, and checked edited trees for only one tick. The combined test catches a lost turn and a bypass. A compiler may fold these paths for ordinary use but must keep the original tree for internal edits.

### Merge order and evidence

Use the candidate as one unit. For a selective landing preserve the registry hookup in f6bca08b and regenerate the site after the last page change. The two sets of generated navigation files auto-merged but disagreed with the registry. The first check had four errors including a duplicate journal heading. Registering the page exposed two missing shell imports. Kept the original drawing, both journal paragraphs, and loaded the shell. The 110-page check now has zero errors or warnings. Desktop and phone control checks and 64 paths passed.

| Head in rehearsal order | Contribution and constraint |
|---|---|
| a52a6b7e listening-frankenbolt-robot-shelf → fa0b6b81 nuclear-relations-148 | Robotics and algebra. Applied the pending registration patch, retired it and kept both sides of three documentation conflicts. Run the steering comparison above. |
| #392 bc264622 | Verification. Fish tests now use the sheet itself. The doubled threshold is a negative control against a common wrong answer. |
| bcba308a shelf-diagrams | Circuit timing. Two relay outputs arrived at tick 3 yet differed by 0.000212 after baseline correction. Same arrival and same endpoint are both weak substitution tests. No shared compiler claimed. |
| faec8006 episode-reference → 00466497 prompt-ops-149 | Linguistics and information retrieval. The same light can belong to two pursuits. The reviewer can move an item without changing its value. Replay both before trying to pass a pursuit ID through a prompt reorder. Their APIs remain separate. |
| #365 75cdb3ec | Evolution. In the larva seed 29 pool replay live score 521.79 fell to 365.45 with learning locked. Short-term adaptation can mask what the genome supplied. This is one example from the two-body, three-seed replay. Both browser checks ran. |
| #378 dd053e52 | Development. Six additional creatures yielded only 5 exact matches among 89 hand lines. A new named robot gene alone cannot establish that a body can grow it. Local regeneration matched the JSON table outside CUE validation fields. CUE unavailable, retained upstream vetted outputs. Merged independently into main at 1b995a22 during the rehearsal. |
| #389 2b46100d → a0ec9874 | Sensory control. Same 128 scenes, seed 156, range part 1 at density 1. Ring vs sine median errors 0.414 vs 0.477 m, 90th percentiles 1.094 vs 1.031 m. The ranking reverses in the tail. One smoke comparison, no superiority claim. Included the later catalog rebuild. |
| #391 ec6844db → 6adf688a | Integration. Adds replay coverage. Put steering in the Node-enabled job and prompt selection in the PyTorch job. Reconciled upstream main and #391 with no file change. |

Replay from this branch with Python, Node, NumPy and CPU torch. Chrome and Playwright are needed for page checks.

~~~powershell
python -m unittest volumes.test_robot volumes.test_robot_live volumes.test_relations volumes.test_relation_steering volumes.test_diagrams agent_shelf.prompt_ops.test_school
python -m volumes.check_relation_volume
python -m language_shelf.episode_check
python -m volumes.check_relations_page
python docs/tools/site.py check
python -c "import sys; sys.path.insert(0,'hopper'); import sway_eval as s; s.torch.set_num_threads(1); print([s.errors(1,1.,a,128,156) for a in ('ring','sine')])"
~~~

The 21 robot, relation and diagram tests and 5 prompt tests passed in separate runs. Radial tables matched 64/64 for each seed 11, 29 and 47. Episode replay, lesson index, verification pool and notebook checks passed. Browser checks are local. Hosted CI remains a separate gate.

### Remaining published heads

Rerun each independently with `git merge-tree --write-tree --name-only --no-messages f60b41e6 <tip>`. Counts are conflicting paths, not a measure of scientific merit. Compare the returned tree to f60b41e6 for actual changes. Do not blanket-resolve binary or generated files.

| Tip | Conflicts | Next decision |
|---|---:|---|
| a8776393 ankle-opposition-replay | 0 | Identical tree. No code to land. |
| 5e6bc4cd hive-schools-97-101 | 0 | Next independent candidate. Replay the 46 changed paths against current apprentice and diagnosis fixtures before attaching to prompt operations. |
| dffc69f1 hive-raw-reader-111 → 5693a179 hive-silence-112 | 14 / 15 | Later tip contains earlier. Compare named-bit outputs on seeds 11, 29 and 47 before selecting any reader weights. |
| a88515b0 project-thread-25jc28 | 0 | Separate GPT-2 scout with partial results. Reproduce the frozen index baseline before combining with other readers. |
| bb881fbe zeta-loop-layout | 3 | Resolve tentacle and volume navigation together and check the contact toy before landing. |
| 578ab4f9 swallow-94 and 14fd7150 recovery/queue-21 | 2 / 5 | PR #366 closed. Both touch sex_predator.cjs. Compare saved genome and lifecycle outputs before recovering any individual change. |
| 443fbcf5 project-thread-2n0ndd | 6 | Old volume navigation overlaps current site. Check the original viewer intent before porting it. |
| 22f669d1 project-thread-sulm3w | 0 | Owner stopped extrapolation. Keep the 175-file archive separate. |
| 128324bb project-thread-6r0g0a, c47e9cc3 supervisor-template, 02bada48 creature-integration-backlog | 1 / 2 / 1 | Reviewer policy, supervisor brief and backlog each need a separate editorial decision. |
| 30f9b9d1 sandbox-blind-assembly | 0 | Adds agent instructions alongside a blind experiment. Separate governance review. |

Nine distinct local tips beyond the remote snapshot were also trialled. One was already in the selected inheritance history and one gave no change. Five conflicted. Two clean unpublished research tips were left local. The fresh-control and project advisers shared #156 with the manager acting as coordinator. The Treasurer recommended one inventory, one controlled join and a verification reserve. The extra site pass earned its cost by finding a broken shell. Keep the built-site check after clean merges. Next question: can a reordered prompt still identify the earlier pursuit when its target is unchanged?

### Decision and effort

Stage the ten heads for review and leave the other fourteen out. All ten ancestry checks passed. The full fish suite ran slowly and I stopped two overlapping runs. The diff touched only HeadClashes. On the Treasurer's second review I restricted the replay to that class. Both tests passed in 211 seconds, including negated and doubled thresholds. Reproduce with `python -m unittest -v volumes.test_clash.HeadClashes`. The whole fish suite and whole repository CI remain unverified locally.

About eleven minutes elapsed including overlapping CPU and Chrome runs, two specialist readings and two Treasurer reviews. No training. Total tokens across agents unavailable. Treasury had no pending charge, zero verified pairs and outstanding balances of 2,614,784 cached, 38,057 uncached and 12,612 output tokens. None cleared. No notebook batch credit claimed.
