## 2026-12-13 21:13 — A graded gain instead of a hard window on the shared floor (prediction)


Owner 19:45, in the thread of PR 353: "Could we use the multiplier to modulate gains in interesting moments and lower in boring ones?" Signed claude:rqoi0l. One agent.

**Reading.** The one-stream ear (log 19:31) already has a gain of 0 on the boring moments (the ticks where the ring forecasts a beat knock) and 1 elsewhere. The question is whether a graded gain does better: a number per pulse, the product of how sure the ring is and how close the pulse is to where the ring expects a knock. The product is the multiplier's job (slow factor = confidence, held; fast factor = the pulse). This first test does the product as plain arithmetic at the pulse port; the compiled multiplier board comes only if the arithmetic version pays.

**Lookup.** `gain multiplier attention surprise`. L161 (mine: a forecast may remove evidence, never add it) sets the form: the gain multiplies a pulse's weight, both as a hit and as a veto, and nothing counts for a pulse that is not there. L101 (an efference copy must err small) suggests that under-ignoring is safer than over-ignoring. L70 (surprise has rival causes): the confidence here falls on any unmet forecast, including a lost knock. L20 (information limit): the ring cannot know a new beat before two new gaps, so the deaf time after a change is mostly not the ear's to win back; I do not expect the gain to fix it.

**Design.** Same worlds, pulses and ring (reader lagOct) as 19:31. Each pulse gets a weight
w = 1 − c · k(distance to the middle of the nearest forecast tick), k a triangle that is 1 at the middle and 0 at ±half-width, c the ring's confidence = share of its last 4 forecasts that were met. A word needs the weights of its matched knocks to sum to 3.5 or more (the hard ear: 4 knocks), and the weights of all other pulses within 1.28 s either side to sum to at most 0.5. Thresholds fixed here, before any run.
Arms: hard window (19:31's third design); soft, half-width 100 ms (same span as the hard window); soft 150 ms; soft with c fixed at 1 (the kernel alone); confidence with a hard window (window on only when c ≥ .5; the confidence alone); true beat removed (bound). Batches 71000, 72000, 73000, never seen, 40 worlds each. Scores as before, split by steady beat and change windows.

**Predictions.**
1. Soft 100 ms obeys 3 to 6 points more than the hard window in steady beat (word knocks near a window's edge keep most of their weight; hard: 62.5% at the 8 beat, 71.7% at the 12), with wrong commands still under 0.5%.
2. The kernel does that alone: c fixed at 1 is within 1 point of the soft arm in steady beat. Confidence adds little where the ring is right.
3. In change windows nothing changes much (within 5 points of the hard window's 20.5%): the beat knocks the ring does not forecast still break the silence, whatever the gain.
4. Soft 150 ms is worse than 100 ms (it shaves more of each word).
5. Whole floor: soft 100 ms obeys 2 to 5 points more than the hard 58.6%, still 15 or more points under the true beat (75.7%).

**What would change my mind.** Wrong commands above 1% with the soft gain (then partial weights are a way of adding evidence after all). Confidence helping in change windows by more than 10 points (then the deaf time was the hard window's doing, not the information limit).
