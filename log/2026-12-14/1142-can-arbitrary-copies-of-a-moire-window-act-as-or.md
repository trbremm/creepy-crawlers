## 2026-12-14 11:42 — Can arbitrary copies of a moire window act as OR


python volumes/moire_copy.py saved volumes/results/moire_copy.json.
41 single and 19 double strict gaps among 2464 recipes with a free threshold.
16 shared gaps. Silent winner [2080,2080]. Choose first widest normalized gap
(w=1,h=2,s=15), 50 of 260 light units. Selection used the whole previous grid.
Shelf OR motivates testing the same union operation on all 65536 subsets of
centers, including empty and overlapping apertures. Each adds bins -c-1,-c
modulo 16. Predict OR of radius-one labels on every integer pair including
phase edits. Rival is accumulated leakage. Independently sum stripe intervals
and compare all unions by bounding maximal negative and minimal positive masks.
Predict +/-0.25 step shift of dial B survives for the chosen threshold.
Find first continuous failure on the old common phases and test arbitrary
common rotation. Check whether more separated copies change the limit.
No refitting. Evidence under volumes/results/moire_union*.
