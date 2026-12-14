## 2026-12-14 08:25 — Integrating three left-behind Codex branches

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L16 (you changed added line matches ~DENS|MS=) Varied density from step 1 is too hard for some parts (medulla 0/7); a curriculum fixes it. **Do:** start at 1x and widen the density mix. ([SCHOOLS failures])
  reflex L164 (you changed agent_shelf/information/raw_volume.py) A reader learns its producer's timing and shape: a one-tick delay cut a reader to 29% (refit 64%); a range cell taught on a sine sway misread a triangle one by 0.9 m, refit it matc
  reflex L45 (you changed agent_shelf/information/raw_volume.py) A first leaf can keep three readings open with a later partner while any fixed pair serves only two. **Do:** declare when the partner is chosen and which events must preserve answe
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L33 (three seeds, which cases selected and which tested) and L34 (tick only what the numbers show) checked for the pool lead below. L164 and L45 fired on `raw_volume.py`; the edit there is an import line, no reader or producer changed. Nothing new is trained here.

**What this is.** The housekeeping pass ([LOG 2026-12-14 03:11](0311-housekeeping-which-upkeep-actually-costs-the.md)) found three Codex branches that never had a pull request and hold work main lacks. The owner asked to integrate them (07:14). Merged into one branch, `claude/project-thread-0bu8ja`, on main 16a6a496:

| Branch (tip) | What main lacked | Merge |
|---|---|---|
| `codex/hive-schools-97-101` (5e6bc4cd) | 46 files: the hive genome-writer (scribe), diagnosis, judgement, apprentice and borrow schools with frozen archives, 5 log entries | clean |
| `codex/sandbox-blind-assembly` (30f9b9d1) | the `SANDBOX:` role (AGENTS.md, SANDBOX_MANAGER.md), the blind assembly experiment with frozen seeds 11/29/47, 1 log entry, 1 pool lead | clean |
| `codex/hive-raw-reader-111` (dffc69f1) | the toy page `docs/volume/branch.html`, two PARTS.md rows, catalog and journal lines, 3 log entries, the page's browser check | 14 conflicts |

Main already had the raw reader's schools and nine parts through PR 380 and commit 36c19fcf, which marked them `school_passed`, `ready: false`. All 14 conflicts were those files; main's versions are kept. `hive_reference.py` is not taken: main's `dialogue.py` supplies it and nothing imports the copy. `codex/hive-silence-112` is not merged: its PR 379 was superseded by PR 380 and its remaining difference is the same raw reader commit.

**Changes of mine.** `agent_shelf/information/raw_volume.py`: import `DENSITIES` from `raw_volume_geometry` (main's `raw_exam.py` crashed with `AttributeError` since the geometry was moved out in 2b0f27b6; no check runs it). `docs/volume/branch.html`: site shell (`site.css`, `site.js`) in place of its old home button; registered in `docs/pages.json` with a card, landing page rebuilt. `PARTS.md`: the two hive rows say "school passed, not ready". New pool lead for the nine parts: `debt/pool/2026-12-14-hive-byte-scanner-reader-and-selector-three.md`.

**Replays on the integration branch** (frozen checkpoints and archives, no training, no model calls; this machine, torch 2.6.0):

- `python -B agent_shelf/information/raw_exam.py`: seeds 11, 29, 47 each 0 errors at 0.5x/1x/1.5x/2x/3x (6,080 local checks per density), archive 2304/2304 reads, 3072/3072 exact tapes, 0 wrong pulses of 185,160 bytes; fresh 2304/2304, 0 of 306,624. Matches LOG 2026-12-13 22:58.
- `python -B agent_shelf/information/volume_reader.py`: three seeds, 0 errors per 800 at five densities, volume 2304/2304 reads and 768/768 actions against the archive's 1864 and 588. Matches LOG 22:43.
- `python -B agent_shelf/information/branch.py`: three seeds, 0 errors per 800, 0 mismatches (sequence, mailbox, archive). Matches LOG 22:36.
- `python -B agent_shelf/information/check_volume_reader.py`: page passes at widths 1280 and 390 with the shell added (flip, move line, rename, raw prompt, reset).
- `python -B agent_shelf/information/borrow.py`: reversed neighbours 227/288 complete, 244 bit errors, 380 XOR errors; original fixed/broken 79/30. Matches LOG 21:26.
- `python -B diagnose_check.py check` (in `agent_shelf/information`): "Exact replay of original measurements, choices and live results" (11: 48, 29: 48, 47: 48, 9900: 40).
- `python -B sandbox/experiments/blind_assembly/check.py` and `fresh.py`: E 128 and F 512 correct for each of seeds 11, 29, 47; active questioning 18 of 18, passive 1 of 18. Matches the README table.

Not rerun: the scribe, judge and apprentice schools need SmolLM2-135M activations (`collect`); their archives are merged as Codex froze them. These are replays of one author's frozen results, not independent verdicts: every result here stays a lead.

**Odd.** The first genome-writer school is a modest result in its own log: 7 of 16 new-wording combinations written exactly. It is integrated as the record it is, not as a working writer.

**Next.** A verifier other than Codex and this session for the hive reader lead; the sandbox lead (`debt/pool/2026-12-14-blind-assembly-identified-six-synthetic.md`) waits the same way.
