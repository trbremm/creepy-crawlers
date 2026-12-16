# Pandora console look and feel

One guide for the local pages Pandora serves (`python -m pandora ui`, also over
`--lan` to a phone). The public site has its own guide, [docs/style/SITE.md](../docs/style/SITE.md);
consoles share its paper and ink so both feel like one lab. Owner, 2026-12-16:
"make our ui ux design uniform", Claude leads. Reference page: `pandora/pair.html`
(Yin + Yang). Agents who change a console follow this guide or propose a change to it
through the mailbox.

## Rules

1. **Stop is always in reach.** A sticky command bar holds the run's state, a run clock
   and the big Start and Stop buttons; on phones the buttons dock at the bottom under
   the thumb. Stop is filled rust, never disabled, sends with `keepalive`, buzzes the
   phone and answers Esc. A per-body Stop sits next to each body's Start.
2. **One live floor, on screen while the controls scroll** (project rule). All bodies on
   one pyrography board (`/pyro.js`: wood ground, burnt trails, stippled balls, glow =
   drive, a thread between partners), at one scale. Wide screens: floor in a sticky left
   column, instruments in the right column. Phones: the floor pins under the bar; on
   short landscape screens it stops pinning. Say on the floor what its frame is.
3. **Instruments, not just numbers.** Per body: a dial (heading needle, motor arc against
   the cap, peak tick), a 30 s trace (speed line over a motor/cap shade) and a mode
   ribbon with its legend. A "What happened" feed lists every change the page saw.
4. **One state line, one tone.** The bar has a dot and a sentence from the server
   (`status`). Tones: grey idle, green live (soft pulse, none with reduced motion),
   amber busy or stopping, rust warning or unconfirmed command. Each body has a chip:
   Idle, Finding, Live, Stopping, Last run, Not in this run.
5. **One wash per body.** Yin rust `#9b4827`, Yang sea green `#245d52`. Use it for the
   body's name, trail, panel border and card edge, nowhere else. Start buttons are
   sea green for every body; Stop is rust.
6. **Say what is not reported.** When the server sends no partner message, LED or
   sense, the card says "not reported by this server" instead of hiding the row.
7. **Numbers the eye can find.** Speed, distance, heading and peak as big
   readouts beside the dial; motor in the dial's centre; tabular figures; units every time.
8. **The page never decides.** No motor, heading or behaviour input from the browser
   beyond what the server's contract allows (start, stop, cap, sense toggles). Safety
   stops and tickets live in the server; the page only shows and asks.
9. **Phone first.** Touch targets at least 44 px, no horizontal scroll at 360 px,
   tested at 360, 390 and 1100+ px (`pandora/test_pair_control.py` does this).
10. **Explanations fold.** One "How to read this page" fold at the bottom; anything a
   person needs for safety (for example "Pandora keeps running when you close the
   page") stays visible.
11. **Screen stays on** during a live run (Wake Lock, where the browser allows it).
12. **Avoid ids the shared CSS styles** (`original.css` styles `#feed`, `#play`, `#details`, `#settings`, `#frame`, `#arena`).

## Tokens

Paper `#f7f4ed`, card `#fffdf9`, line `#ded5c7`, ink `#2f2822`, soft ink `#6b5b4b`,
stop `#9e3519`, warning `#a5671c`, plot ground `#f6eddc`, grid thread `#e2d3ba`.
Titles Georgia, text Segoe UI or system sans (the console CSP allows no web fonts).

## Pages

| Page | Route | Follows this guide |
| --- | --- | --- |
| Yin + Yang | `/pair` | yes (2026-12-16) |
| Yang SPRK+ | `/sprk` | not yet |
| Yin BOLT / T1 | `/bolt` | not yet |
| Knock | `/original` | not yet |
| Light | `/light` | not yet |
| Choices | `/choices` | not yet |
| Workbench | `/` | not yet |
