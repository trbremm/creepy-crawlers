## 2026-12-08 09:14 — The tentacle page runs the ported parts (touch cells, port, port bend cell), checked against Python; what is still hand-written, and what to train next


**Ask (owner, 2026-12-08 09:01):** "Port the real volume to the tentacles. Collect lessons on what to train next from it, glue wise (the least hand written parts we can)." Reading: make the tentacle page (`docs/tentacle/`, "Feel, then grab") run the parts joined through the port of LOG 07:22 instead of the hand-written glue, check JS against Python, then list what is still hand-written and rank what to train to replace it.

**What was done** (branch `claude/project-thread-idlgi7`):
- `walk/tentacle_toy/feel_ref/export_port.py` (new): exports the sender head (`tport_head_n16_3`, on touch school `ttouch2_n16_shared_3`, the school the page already used) and the port bend cell (`tport_bend_1_trk`, 408 numbers) into `feel.json` (`port` key; `--merge` writes both `walk/tentacle_toy/web/` and `docs/tentacle/`), plus a Python reference (6 test touches tick by tick; 300 touches for the held rate).
- `walk/tentacle_toy/feel.js`: `touchPort(B)` (each segment's cell writes its own slot) and `bendIn` (the bend cell reads either its port slot, or the old glue). Old behaviour unchanged when no port weights are loaded.
- `walk/tentacle_toy/portparity.mjs` (new): Node check against the Python reference.
- Page (`walk/tentacle_toy/web/index.html` = `docs/tentacle/index.html`): a **Join** switch: port 0.4 s late (default), port at once, hand-written glue. The port is drawn as rust ticks along the arm from the end of the press (faint until it switches on). Per-join counts in the session note. "How it works" rewritten for the port.

**Checks:**
- Python, 300 test touches (seed 77,716), port on at 0.4 s: held 92.3%, the same as `tport_late.json` (receiver 1 × school 3).
- JS against Python (6 touches, 150 ticks each): port max diff 1.5e-6; arm joints max 5.7e-6 m; object max 1.4e-5 m; held agrees 6 of 6. The differences are Python's 32-bit floats.
- Page in headless Chromium, 2 min per join at ×8, the page's own random touches: **port 0.4 s late 145 of 156 held (93%)**; hand-written glue 123 of 155 (79%; offline 81% for this seed). No console errors. One run, one seed pair: the offline numbers (3 × 3 seeds) are the ones to quote.
- Odd, fixed: drawn during the press, the port showed ticks on every segment. The head was trained on the cells' final state only, so its output means nothing mid-press. Now it is drawn from the end of the press.

**What is still hand-written in the tentacle** (feel-then-grab; four arms; the reach-feel-grab volume):

| # | Piece | Where | Kind |
|---|---|---|---|
| 1 | The port switches on 0.4 s into the grab | feel-then-grab | a constant, found after the fact (LOG 07:22) |
| 2 | The bend cell is a copy of a hand rule (curl joints within 0.4 m below the touch by 8 rad/m, carry the load read from MuJoCo) | feel-then-grab, four arms | teacher; the copy's ceiling is the rule |
| 3 | The port's form (spot 0.1 m wide, side as sign) | both cells | a designed standard, like the labelled port. Keep. |
| 4 | Replay: one live skin reading is played to the touch cells as if it were a whole trained press, because live they know the side only after 0.4–0.8 s | four arms | a hack around a school trained on a still arm |
| 5 | Four arms: the bend cell is still fed by the old glue (one segment, one side) | four arms | glue |
| 6 | Notice (nearest ball in reach) and who goes for which ball | four arms | rule |
| 7 | Reach aim (tip to the ball, aimed ahead) and carry to the mouth | four arms | hand-written controller |
| 8 | Grip reflex: touch → outer suckers on | four arms | reflex rule |
| 9 | Reach-feel-grab volume: copied from a hand scaffold (planned-pose reach, latch, wrap), and its reach is told the object's position ("eye") | `tentglue.py` | teacher + given input |
| – | Reflect, re-anchor | four arms | operations on a part, not glue. Keep. |

**Bug and critters, from their logs (not checked here):** the bug's parts join through ports with no glue between them (gait wave, cord, leg, seek; LOG 09:08). But each part copies a hand teacher (leg reflex of `bug/handcheck.py`, seek formula in `bug/seek.py`). The critters' own skill brains were not reviewed.

**Lesson across both creatures:** joins are no longer the hand-written part. **The teachers are.** Every learned part so far copies a rule someone wrote, so the rule is its ceiling. The next gains come from (a) parts that decide their own timing, (b) senses that work on a moving body, and (c) training from the outcome (held, eaten) after the copy.

**What to train next, ranked** (fewest hand-written pieces per unit of work):
1. **A sender that says when its touch has settled** (removes #1). Give the touch head a third port number, "ready", trained to come on once the guess stops changing. The receiver acts on the spot only while ready is on. 3 seeds; test that it matches or beats the 0.4 s constant (88% mean on 16 segments) without being told the time. Small; same scripts.
2. **A touch school that reads a moving arm live** (removes #4, then #5 with no training). Train on skin from a moving, curved arm (`skinOf` already models it) with the same port output. Then the four-arm game can feed the port bend cell directly. Medium: new data, same cell.
3. **Bend cell trained from the outcome** (lifts the ceiling of #2). Start from the copied port bend cell; ES on held (with the anti-fling score). Only 408 numbers, so ES is cheap. Predict ≥ +3 points on 16 and 24 segments in 2 of 3 seeds. ES on the glue alone gave +2–5 before (LOG_tentacle 12-06), so this is uncertain.
4. **A target port for reaching** (toward removing #7 and #9's eye). A goal spot in the arm's frame, written by a sense part and read by the reach cell, in the same convention as the touch spot.
5. **A learned "notice and choose" part** (removes #6). The curiosity ladder's "notice" school learned in 3 of 3 (LOG_tentacle 12-04). Give it a port out and let it pick the target.
6. Grip reflex as a part (#8). Easy, low value; do it with 3.
- **Bug:** the same move as 3. Fine-tune its parts on food eaten, starting from the copies. Also its log's own next step, an antenna part.

**Next:** start with 1 (cloud, light) unless the owner picks another.
