## 2026-12-09 10:55 — Web spinner toy: flicker fixed (status line wrapping resized the board)


Owner (09:53): the spider web toy flickers, the aspect ratio of the points seems to flip-flop.
Reproduced headless (Playwright, canvas size sampled every 30 ms for 1.5 s): at 1280 px wide the canvas switched between 522x473 and
522x454 all the time. Cause: the sticky board has a fixed height; the two-line status text under it wrapped to three lines on some ticks
(tick count and laps change its length), so the canvas box shrank and grew and the web was redrawn at a new scale each time.
Fix (`docs/spider/index.html`): status has a fixed height, no wrapping; the canvas sits absolutely inside its own box and the
ResizeObserver watches the box, not the canvas; pin.js pins the box. After: 522x473 constant at 1280, 515x473 at 1440, 360x300 at 420
(260x217 once pinned in the corner pane, as intended). No script errors.
