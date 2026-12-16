## 2026-12-14 11:16 — Cave paintings for a playable timeline

PROMOTE. Seven illustrated stops from the Journal. Expect choosing a date to
change the picture, story and evidence together. Moving the light should
change the moth's next flight independently of the day. Check pointer,
keyboard, deep links, reduced motion and phone layout on the actual page.
The moth is an illustrative guide with hand-written steering.

[The painted cave](../../docs/timeline/index.html) uses paint.js for the
stone, handprints and Pyro drawings, and cave.js for dates, steering and
light. Added entry links in docs/index.html, journal/index.html and
notes/index.html and maintenance notes in docs/README.md. No build.
The Journal supplies each dated account, including the [gap school](../2026-12-09/0850-gap-and-choose-rings-fail-a-ring-cannot-pick.md).

Playwright Chrome over loopback at 390 and 1280 px. Both passed seven
distinct wall renders, 14 destination checks including fragment targets,
flight toward a new light, pause, keyboard movement, date selection,
refresh at #12, Journal, Field notes and Home routes. The phone started
with reduced motion. No overflow or console errors. Inspected opening
screens at 390 and 1100 and pulled the spider's upper legs further into
frame. To repeat, serve docs/ with python -m http.server --directory docs,
open /timeline/#9, aim left, then choose each day and follow the links.
These are illustrations of earlier work. No new training or release.

