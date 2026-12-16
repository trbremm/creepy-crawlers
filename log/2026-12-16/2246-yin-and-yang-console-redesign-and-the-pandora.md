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

### Update 23:40 (owner 23:28: "that's it? I am deeply underwhelmed")

v1 was a restyle. v2 makes the page an instrument, still layout and drawing only (protocol code unchanged):
- One shared pyrography floor (`/pyro.js`) with both balls at one scale: wood board, burnt fading trails,
  stippled balls, glow sized by motor, burnt heading arrow, a sagging thread between the partners (darker if
  the server ever reports partner traffic), scale bar, "forward is up for each ball".
- Per ball: dial (heading needle, motor arc vs cap, peak tick), 30 s speed trace over a motor/cap shade,
  mode ribbon with legend, readouts (speed, distance, heading, peak).
- "What happened" feed diffed from the snapshots (run start, first sample, mode changes, cap changes,
  stop requests, run end, connection errors), run clock, Esc = Stop both, phone buzz on Stop,
  Wake Lock during a live run, Start/Stop docked at the bottom on phones.
- Caught two bugs while looking: `position:fixed` inside a `backdrop-filter` bar stuck the phone dock to the
  top; `#feed` is styled rust by `original.css` (renamed `#events`). Both now in pandora/UI.md rule 12.
Checked: test_pair_control 4/4 (Chromium), screenshots 390x844 and 1366x860 with a simulated two-ball run
(circling Yin, weaving Yang, mode switches), no page errors.
