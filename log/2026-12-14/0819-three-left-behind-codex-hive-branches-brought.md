## 2026-12-14 08:19 — Three left-behind Codex hive branches brought onto main

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L16 (you changed added line matches ~DENS|MS=) Varied density from step 1 is too hard for some parts (medulla 0/7); a curriculum fixes it. **Do:** start at 1x and widen the density mix. ([SCHOOLS failures])
  reflex L164 (you changed agent_shelf/information/raw_volume.py) A reader learns its producer's timing and shape: a one-tick delay cut a reader to 29% (refit 64%); a range cell taught on a sine sway misread a triangle one by 0.9 m, refit it matc
  reflex L45 (you changed agent_shelf/information/raw_volume.py) A first leaf can keep three readings open with a later partner while any fixed pair serves only two. **Do:** declare when the partner is chosen and which events must preserve answe
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-14 08:14: "Integrate the left behind". Three Codex branches from the night of 12-13 held one commit each and never got a pull request. Integrator work, claude:teflns. No new experiment; these are replays of Codex's frozen results on a second machine (cloud Linux, torch 2.15 CPU, Node 22).

Lookup: L166 (a check outside CI checks one machine on one day) is why each branch's own check was rerun here before merging. L164 and L45 fire on `raw_volume.py`; nothing was retrained or rewired, so they do not apply.

### What came in

| Branch | Commit | What it holds |
| --- | --- | --- |
| `codex/hive-schools-97-101` | 5e6bc4cd | Five schools for a genome writer: scribe1, apprentice1, diagnosis1, judgement1 and a borrowed reference (51 files, logs 12-13 21:26 to 22:06) |
| `codex/hive-raw-reader-111` | dffc69f1 | Radial volumes that scan raw prompt bytes, read named bits and choose the next question; toy `docs/volume/branch.html` (logs 12-13 22:36, 22:43, 22:58) |
| `codex/sandbox-blind-assembly` | 30f9b9d1 | The `SANDBOX:` role (AGENTS.md, SANDBOX_MANAGER.md) and its first experiment, a graft that becomes a donor (log 12-14 00:40, pool lead) |

### Conflicts and how they were settled

- The raw-reader branch (23:19) conflicted with main on 13 files it shares with later Codex work (36c19fcf, 01:04, "Keep school passes experimental pending independent shelf verification"). Main's versions were kept for `branch.py`, `raw_exam.py`, `raw_volume.py`, `volume_reader.py` and the nine `hive_{raw,reader,branch}_s{11,29,47}.json`, so the nine parts stay `ready: false`, `school_passed: true`. The nine checkpoints were already identical.
- PARTS.md: both new paragraphs kept.
- `docs/volume/branch.html` had no site shell and no registry entry: added `site.css` and `site.js`, registered as a sub page of the volume viewer.
- `agent_shelf/information/raw_volume.py` on main no longer exported `DENSITIES`, which `raw_exam.py --export` reads (AttributeError on main before this merge). One import restored.

### Replays on this machine (nothing trained)

- `python -B raw_exam.py --export`: seeds 11, 29, 47, 0 errors at 0.5x, 1x, 1.5x, 2x, 3x; archive 2304/2304 reads, 3072/3072 prompts exact.
- `python -B volume_reader.py --export` and `branch.py --export`: seeds 29 and 47 shown, 0 errors per 800 at five densities; reader 2304/2304 archive and 864/864 fresh; selector 0 mismatches. The exports rewrote `docs/volume/{raw,reader,branch}.js` with different float digits; Codex's delivered files were kept.
- `python -B diagnose_check.py check`: "Exact replay of original measurements, choices and live results" (seeds 11, 29, 47 at 48, world 9900 at 40). `transfer` and `witness` run to the end.
- `python -B sandbox/experiments/blind_assembly/check.py`: seeds 11, 29, 47, E 128 correct and F 512 correct each.
- `docs/volume/branch.html` driven in Chromium at 1280 and 390 wide (Node Playwright, the same clicks as `check_volume_reader.py`): no page errors, captions and verdict as the check expects. The Python check itself asks for a Chrome channel and was not run.

### Not checked

- scribe1, apprentice1 and judgement1 were not replayed (they need SmolLM2 weights or have no replay command I found).
- The blind-assembly pool lead has no verdict; this entry is not one.
- None of the new checks is in CI.

### Next

The `SANDBOX:` shortcut is a new rule in AGENTS.md that arrives with this merge; flagged to the owner in the thread.
