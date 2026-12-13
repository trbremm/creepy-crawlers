## 2026-12-13 11:20 — Protecting future distinctions across three successive cuts

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L45 (you changed agent_shelf/information/criticality.json) A first leaf can keep three readings open with a later partner while any fixed pair serves only two. **Do:** declare when the partner is chosen and which events must preserve answe
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


#31 follow-up after weak transfer at four ticks. L45 and breadth.py suggest
protecting the set of old answers, even when replacing one answer with another
would leave the count intact. On untouched seeds 128..255, remove three edges
successively. Compare weakest edge, least determinant-score change, local
information at three ticks, mean information at three and four, and that mean
subject to keeping every previously separate pair at both times (stop if none).
Recompute after every cut. I predict lower incidence of lost old readings with
the guard than without, at the price of fewer cuts. Compare completed triples
on the same seeds. Use fresh amplitude noise, report each delay separately.
On the unchanged network compare prototype accuracy from tick three with
prototypes refit at tick four on the same tick-four probes.

After the pole correction the guard kept all prior readings on 123/128
networks at each time separately. Without it, 118 and 117. The guard
allowed three cuts 126 times. Reader accuracy changed from 29% to 64%
after recalibration. [Exploratory lead and replay](../../agent_shelf/CRITICALITY.md).
