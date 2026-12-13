## 2026-12-13 12:03 — Growing under a hidden clock with a shared reader

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L54 The rhythm fly reads the beat, not the lamp: a stranger lamp continuing the rhythm inherits the steering (3 seeds), and without a copy of its turn the fly cannot tell its own turn from a second la
  reflex L45 (you changed agent_shelf/information/growth.json) A first leaf can keep three readings open with a later partner while any fixed pair serves only two. **Do:** declare when the partner is chosen and which events must preserve answe
  reflex L46 (you changed agent_shelf/information/growth.json) A one-tick delay left the old reader at 29% world accuracy while refitting recovered 64%. **Do:** refit on the changed clock and retest the same probes before declaring a lost dist
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

L46. Reuse 34 training and 35..37 fresh stimuli, pooling times 3,4,5 but
withhold time from the readout. Expect one pair-selected addition to beat
a fixed middle clock policy on some layouts but leave unresolved pairs.
Try a second tap only for residual gaps. Contrast greedy with exhaustive
two-tap search to detect synergy. Match the relay against same-lag storage.
No live run as the first timing comparison did not require a learned cell.
Observed. A shared reader and one tap recovered 24/28 pairs in every
layout. It always chose the same tap as tick-four timing. Two taps on the
original outputs could reach 28 on 134 and 124 but never on 123. A delayed
wire matched pair coverage. Next let a newly added part expose its output.
