## 2026-12-08 14:10 — Squishy tentacle arms in the feeding games


Owner, 13:04: "We need to have a softer collision on the tentacles, they should be squishy".

**Change**
- Page (`walk/tentacle_toy/web/index.html`, copied to `docs/tentacle/`): a global switch "Arms feel: Squishy (default) / Hard (as before)". `squishXml` adds `priority="1" solref="0.04 1" solimp="0.5 0.95 0.015"` to every arm segment geom (`g<k>`, or `A..H g<k>` in the holes game). priority 1 makes the arm's softness win in every contact it is in.
- `core.js`, `core3.js`, `two/core2.js` (inlined in the page): `from_xml_string` calls the page's `squishXml` if it exists. In Node it doesn't exist, so the parity scripts still run hard contacts, as trained.
- "Feel, then grab" (feel.js world) and the touch school world keep hard contacts on purpose.
- `squishfeel.mjs` (new): the trained field-port grab with hard vs soft arm contacts on the same touches.

**Numbers**
- Trained grab, 100 page touches, field port at once (`node squishfeel.mjs '<attrs>' 100`): hard 79. Soft settings, from softest to stiffest:
  - `solref .05, solimp .4 .9 .025`: 61.
  - `solref .03, solimp .6 .95 .01`: 73.
  - `solref .04, solimp .7 .95 .008`: 70.
  - So the trained grab stays hard.
- Feeding games, headless, fast ×8.
  - Squishy (`.04 / .5 .95 .015`) against hard, 60 s games: one-arm feeding ate 23, 22, 17 against 8, 6, 12. Four arms from holes ate 17, 22, 24 against 3, 6, 5.
  - Second round, 40 s games, 2 per setting:
    - Chosen setting: feeding 10, 10 and holes 12, 16.
    - Stiffer `.03 / .7 .95 .008`: feeding 0, 9 and holes 6, 14 (inconsistent).
    - Default stiffness with priority: feeding 4, 7 and holes 6, 5 (like hard).
  - The 3-D feeding game runs with squishy arms (33 eaten in 159 s, no errors).
- How deep objects press into the arm, chosen setting: median 1.1–1.8 cm, 95th percentile 3.8–6.3 cm, max 6.6 cm. Hard: max 1–3.3 cm.

**Odd**
- The gain is large (2–5×). The hard holes game logged "32 first touches, 28 slipped off again". Soft contacts give a bigger, damped contact patch, so the suckers and hook keep objects that a hard surface bounces off.
- A big object can sink about 6 cm into a 2–5 cm-radius arm. That is squishier than real flesh. A stiffer setting kept less food and was inconsistent.
- Few games per line: these numbers are rough.

**Next:** retune the reach cells or the hand brain for soft arms only if the owner wants it.
