# Dreamscape · codex:dreamscape

"Dreams: setup a diverse training arena to run locally over night in the computer. With many of our creatures, but mostly frankenbolts"
"Call it Dreamscape"

Prediction before launch. Reproducibility requires a saved round to produce identical
next states and measurements in fresh offline workers. Any mismatch blocks launch.
Lookup dreams/frankenbolt surfaced L148 (keep movement in the sensory loop).
Reuse Pandora's ring worker, Mendel Aster family and partners, the rolling twin,
grown-probe pillbug trips and Pandora's kraken lab. Separate native habitats.
Aster write counts should advance. Lower error than its uncorrected forecast
on the same trajectory is an open question. No selection or hardware.

## Initial checks

Base 9837c174. Python with Node 22.17. See [run and replay](../../pandora/DREAMSCAPE.md).
The first pillbug attempt used a world seed as a frozen board number and
failed. Use board 1 and vary the world. Pilot seed 171200 included
aster_survival and aster_turtles in place of soft and firm, using their
same-named Mendel and volume modules. The second round replayed identically.
Round three failed inside aster_survival.mjs. Its genome allows 512 combined
pending and historical traces and the schedule calls for 539 writes by the end
of round three. Turtles inherits that supplier. Neither is used overnight.
The replacement pair uses the two extremes in mendel.aster.STRENGTHS.
Keep the original capacity guard intact. Below-normal priority also starved
under concurrent work, so use one ordinary worker with a timed pause.

Reproduce in two fresh directories with --seed 171217 --rounds 2.
SHA256 of the JSON checkpoint bytes after each round matched between an
independent two-round run and the timed run, including all memories and totals:

1. 2dda76af8ef3c3f76cb741370408f96dd36013d9526ff6df44375fe076bd43e1
2. cfe5e45dcc8c5cc097c263436e954f51c7e079db9a55ce697fe3bcc6e563454e

Each Aster-family counter including Yang reached 359 after sand. Yin has no
such counter. This checks persistence and repeatability only. No claim of
transfer, overnight stability, hardware benefit or a new ready part.
