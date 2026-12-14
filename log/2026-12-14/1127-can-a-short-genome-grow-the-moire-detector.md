## 2026-12-14 11:27 — Can a short genome grow the moire detector


Solo isolated simulation at 518229e with local width probe. Queue #151 closed.
Instead of tuning the earlier signed detector for registration, test whether
a repeating binary sheet can replace it altogether. Borrow the shelf grammar
idea of compiling an editable recipe, no existing robot compiler integration.
Four genes specify common stripe width 1..8 sixteenths, detector repeat
4,8,16 bins, aperture 1..repeat-1 and starting bin. Grow by copying. Compare
light through holes with light blocked. Ties reject. No fitted threshold.

Predict that matching the repeat to the relation will recover both single
and opposite windows with no errors, including the former +/-2 failure.
Rival: sparse examples select a fragile phase or the compiler supplies the
answer by its repeat choices. Exhaustively maximize worst signed fraction
of total light on the same 16 examples as 11:15, seeds 11,29,47. First
lexicographic tie wins. Compare locked half width and locked repeat 16.
Freeze before replay on remaining 240 pairs. Move start back two bins
for a +2 target shift without refitting and compare unchanged on all 256.
Stress at +/-0.25 dial step on B for each original pair, preserving labels
(boundary 1.5). Stop after grid and independent replay. Any miss refutes
exact transfer in that condition. Save genes and errors in
volumes/results/moire_genome.json via python volumes/moire_genome.py.
