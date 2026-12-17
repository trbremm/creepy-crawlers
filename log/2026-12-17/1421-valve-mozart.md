# Does inhibition need to keep pace?

Prediction before replay at e916f3e55bf6abf97cde2f9e2b88ffc2acce7796, lab 217.
Lookup found no shelf job. Reuse L237 reversal, [valves](1407-valves.md)
and [following](1332-following.md). Astra CLI unavailable, use its saved
river-valve-reversal card. Intervene on travel time alone. I expect the
strict advantage across gaps at matched speed, repeated replies under
mismatch and exact recovery when both clocks double with the gap.
Adjacent-gap reversals or failure to recover would change my mind.
Replay 237 through 260, same walks and questions, no development changes.

## Method

Run python -m pandora.valve_mozart from the root and compare the emitted
valve_mozart.json with the [saved copy](../../pandora/results/valves/valve_mozart.json). Keys give route, ticks
between consecutive input sites, inhibition lag and launch gap in ticks.
The input visits each site for one tick, leaving empty ticks when slow.
Gap parity changes relative phase on a two-tick grid. No autonomous clock
runs between stimuli. Gap 68 clears a 33-site walk and either lag.
The assay asserts identical isolated replies after that gap and exact
event time dilation for matched gaps 1 through 4 versus 2, 4, 6, 8.

Only active coordinates enter Relay.tick. The scorer uses the unique
walk positions to attribute events. A silent pulse gets zero events,
a repeated pulse gets two or more, and wrong counts a single wrong sign.
Both requires one correct event per pulse. Shared tick counts pairs with
any coincident events across pulses, a possible merge on a time-only
readout. Both_shared_tick restricts that count to otherwise clean pairs.
Distinct sites stay separate in this relay. Counts weight duplicate
probes as in the original. The ten branch field, relay and valve unit
tests passed.

## Result

Each of 108 settings scored 36,864 pairs. Across gaps 1 through 8 and
68, strict and ordinary forward had identical per-board counters.
Both scored 36,113 whenever step and lag matched (1/1 or 2/2), 645
otherwise. Reversal scored 645 throughout. All dilation assertions passed.

At gap two strict 1/1 had 231 repeated, 470 silent and 50 wrong second
responses. Two pairs shared a tick. At 1/2 there were 35,749 repeated,
470 silent, zero wrong and 34,862 pairs sharing a tick. Even at gap 68
the repeats persisted while coincidences vanished. No clean pair shared
a tick anywhere. A partial rescue can mislead. At 1/2 gap one the second
pulse repeated only 20,038 times but both still scored 645. Reversal also
gave 20,038 repeats precisely at gap equal to step plus lag, consistent
with the leader inhibiting the following neighbour.

Direction helps when the veto arrives at the next contact. Requiring a
specific launch gap would miss this dependence. Test local speed jitter
before relying on it. Supplied inhibition law and frozen source walks,
same path twice, no independent streams or live animal. This scoped
extension belongs with the existing valve lead.
