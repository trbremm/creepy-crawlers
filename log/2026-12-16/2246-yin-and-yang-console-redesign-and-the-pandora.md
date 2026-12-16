## 2026-12-16 22:46 — Yin and Yang console redesign and the Pandora console guide

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L50 (you changed added line matches ~select|chooser|policy) A chooser only pays if cases need incompatible actions: per-start best choices gave the third palm lift no more than the best fixed clock (8/12); BOLT's brake forecast matched alwa
  reflex L208 (you changed pandora/UI.md) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner asked (22:39): find the local Yin/Yang control page and improve its UX; then (22:42) make
the UI/UX uniform with Astra through the board and mailbox, Claude leads.

**Found.** `/pair` in Pandora (`pandora/pair.html`, `pair.js`, served by `python -m pandora ui --lan ...`).
Roland's working copy matched Astra's pushed branch `codex/yin-yang-dashboard-20261216`
(d47cf80e, live 0-255 motor cap slider, estimated trails). Roland also had uncommitted Astra edits in
`paired_roll.py`, `yang_roll.py`, `partner_live.py` (Atlas + thump partner brains); left untouched.

**Changed (layout and drawing only).** Branch built on d47cf80e.
- `pandora/pair.html`: sticky command bar (state dot + sentence, Start both, Stop both); live view in a
  sticky left column on wide screens, pinned under the bar side by side on phones; controls column
  with the cap card, one card per ball (state chip, Start/Stop, details, partner/LED row), folded notes.
  The "keeps running when you close the page" note stays visible.
- `pandora/pair.js`: same requests, tickets, poll timers, keepalive stop, legacy lease and pagehide stop,
  same slider semantics. New: per-ball chips, bar tone, fading trail, partner/LED row that shows
  `link`/`voice`/`led` fields if the server ever reports them and otherwise says "not reported by this server".
- `pandora/UI.md`: the console guide (9 rules, tokens, which pages follow it).
- No change to `pair_control.py`, brains or safety stops.

**Checked.** `pandora/test_pair_control.py` (4 tests, incl. the Playwright run at 360, 1100, 390 px:
no horizontal scroll, start, cap 7 -> 255 -> 0 live, stop Yin keeps Yang live, page closed keeps the run,
Stop both) passes with Chromium in the cloud (the test asks for Edge, so the channel was swapped in a
throwaway copy). Screenshots at 390x820 and 1280x800 idle, live and scrolled: stop and both live panels
stay on screen.

**Not checked.** Real balls over the LAN on the owner's phone.

Next: mailbox note to Astra with the guide; board cards for moving `/sprk`, `/bolt`, `/original`,
`/light`, `/choices` and `/` to it.
