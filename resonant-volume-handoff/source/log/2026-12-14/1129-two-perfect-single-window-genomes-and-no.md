## 2026-12-14 11:29 — Two perfect single window genomes and no opposite pair


python volumes/check_moire_genome.py, stdout in volumes/results/moire_genome_audit.txt.
Exact edge intersections reproduced all 18 saved evaluations and interventions.
Two of 2464 recipes solve all 256 single cases strictly. None solves both
opposite windows, even allowing ties to reject. The selected opposite
design split light exactly evenly on all 256. Maximizing worst margin
rewards silence when alternatives go negative. Its 150/240 correct
are all negatives. Locked half and locked single aperture had 90 and
150 opposite errors respectively. Single errors with locked half 45
each, locked single same as free. Restriction: both input widths tied,
one repeating aperture shape, integer bins, fixed majority comparator.

Seeds 11 and 47 selected [6,16,4,14]. Grow holes 14,15,0,1. Changing
14 to 12 alone cut shifted errors from 64 to zero of 256. Both quarter
step stresses also zero. Seed 29 selected [1,16,2,15] with 16 held misses,
16 after editing and 16 per stress. These splits share cases. No general
robustness claim. The recipe inherits a compiler and an external search.
Compare 11:16 signed mean mask, 30 single and zero opposite misses.
Next separate the comparator from the aperture by checking whether the
lowest positive light exceeds the highest negative at any threshold.
