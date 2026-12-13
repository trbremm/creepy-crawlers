## 2026-12-13 11:34 — Rerun every fish clash in CI

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
  lesson L42 A hand scaffold in the body's Python (the fish's demodulator) lowers to declared exact board ops (`times`, `over`, delays) and replays < 1e-12. **Do:** put scaffolds in the board via `volumes/lowe
  lesson L43 A capability plan written by reading the code still got 2 of 9 want lines wrong (wrong clock checkpoint, a missing quarter-turn delay); only a parity replay of the lowered board against the refere
  reflex L38 (you changed .github/workflows/volumes.yml) Exports are not bit-reproducible across machines or torch builds (float32 moves ~1e-6), which broke the 1e-10 fly replay. **Do:** pin exports to the checkpoint's SHA and never rege
  reflex L41 (you changed .github/workflows/volumes.yml) `main` moves fast and refuses a PR that is behind it. **Do:** merge `main` in (or `update-branch`), wait for the five checks, merge at once. ([merge gate])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L60 (run clashes on the board and on a merging control) and L41 (merge main first) apply; L43 is why the round trip stays in CI.

**What changed.** `.github/workflows/volumes.yml` (compiler-replay) now runs `python -m volumes.clash` on the v1 sheet against `volumes/held/fish_twowant.json` and on the v2 sheet against `volumes/held/fish_twowant2.json`. `volumes.clash` exits 1 on any failed row, so every PR reruns every line's clashes (hive lesson; PLAN_ir.md "Still to do" item 1 now closed). Each run takes about 10 s.

**Numbers today (1 board each, deterministic replay).**
- v1: 7 runnable rows pass (clock, send, decode, bend, 2 keep_apart shares), 4 prose rows not runnable (head locate/turn/vigour, wave, carry).
- v2: 5 runnable rows pass (clock flip -0.18 to +0.24; wave gap min 1.05; carry_steer +0.41..0.49 / -0.49..-0.43 / cross -0.03..0.02; carry_vigour 1.03..1.06 / 0.42..0.51 / cross 0.0; bend exact), 3 head rows not runnable.

**Not done.** L60's control half (every clash also run on the one-carrier control, expecting it to fail) is not in CI yet; it needs a held control board per sheet. Head lines still need a numeric form before they can run.
