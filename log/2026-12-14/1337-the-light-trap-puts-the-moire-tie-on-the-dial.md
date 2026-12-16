## 2026-12-14 13:37 — The light trap puts the moire tie on the dial


Can two different patches of light give the same total? See LOG 2026-12-14
11:29, 11:42 and 11:45 and volumes/results/moire_union.txt. The earlier
quarter-step grid used 50. The new toy uses the later strict cutoff 4208/129.

Added docs/volume/windows.html and windows.js with scaled integer overlaps,
a card in docs/index.html, a link and phone select fix in docs/volume/index.html,
the day entry in docs/journal/index.html and chapter 15 in docs/notes/index.html.
Added docs/volume/slits.svg for the missing browser icon on this route. Static files.

Ran python volumes/check_moire_detector.py (4 ties rejected, 64 edits checked).
Local HTTP and Playwright Chrome at 390x844 and 1280x800. Compared signal(a,d,j,c)
for (80,1) and (129,-2), j=0..64 and all subsets of {0,14} against
detect(Q(a,129),Q(a+j,129)+d,c). All 520 masks, totals and decisions agreed.
No seeds, training or hardware. Right twice from reset gives 4208 vs 4208,
then 4080 vs 4336, all over 129. Reset and open 14 to admit all 260 below.
Tried keyboard, chapter, book, volume and Home routes, floating view and links.
After fixing 239px overflow and favicon 404, no overflow or console errors.
Scoped git diff --check passed. Local only. Next question for play is whether
two separate readings can distinguish the tied pair.
