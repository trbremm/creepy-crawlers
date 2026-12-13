## 2026-12-13 10:56 — The fish's clashes run on the compiled board; one carrier control

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L09 Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidate job in the boa
  lesson L42 A hand scaffold in the body's Python (the fish's demodulator) lowers to declared exact board ops (`times`, `over`, delays) and replays < 1e-12. **Do:** put scaffolds in the board via `volumes/lowe
  reflex L38 (you changed .github/workflows/volumes.yml) Exports are not bit-reproducible across machines or torch builds (float32 moves ~1e-6), which broke the 1e-10 fly replay. **Do:** pin exports to the checkpoint's SHA and never rege
  reflex L41 (you changed .github/workflows/volumes.yml) `main` moves fast and refuses a PR that is behind it. **Do:** merge `main` in (or `update-branch`), wait for the five checks, merge at once. ([merge gate])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**What.** `python -m volumes.clash volumes/ladder/twowant.sheet.json volumes/held/fish_twowant.json` (new volumes/clash.py). It runs each want's clash on the built board, which is the hive lesson "rerun every line's cases on change" (agent_shelf/DESIGN.md). A clash runs only when its situations are numbers on board inputs; anything else is reported as not runnable, never guessed. `shares[].keep_apart` pairs ("s = +0.4, v = 0") run for 80 ticks each, and every decoded copy of a carried want must differ by at least half the written difference. That bar is my provisional choice and should become a sheet field.

**Result on the board (1 run each; the board is deterministic).**
- pass: /fish/cord/send; /fish/cord/decode (s_k .42-.50 in case 0, v_k .42-.51 in case 1, all 12 joints, tick 40); both keep_apart pairs (separation .42 and .84 against bars .2 and .4).
- not runnable (6): the 3 head wants (gaps); clock (situation is a note); wave ("one beat"); carry ("step to 0.5"); bend (sets the internal ports s_k, v_k).

**Control: both wants on one carrier** (quarter_ticks = 0, the shared_same arm that must fail).
- keep_apart fails as it should: separation 0.
- **The decode clash still passes.** It only checks v_k in case 1, so a decoder that reads vigour as steer meets it. The sheet's own rule "decoding vigour as steer" is not encoded in its expect rows. Asked the IR thread to add the cross rows (s_k ≈ 0 in case 1, v_k ≈ 0 in case 0) and a differ row for send, whose interval [-1.5, 1.5] cannot fail.

This is the same lesson as the hive menus: a test that both the right and the wrong build pass cannot choose between them. It was found by running the control, not by reading the sheet.

Tests: volumes/test_clash.py (the runnable clashes pass; the one-carrier control fails keep_apart), now in CI.
