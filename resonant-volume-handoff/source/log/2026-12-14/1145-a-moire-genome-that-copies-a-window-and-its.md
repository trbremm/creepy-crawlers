## 2026-12-14 11:45 — A moire genome that copies a window and its exact drift limit


Try python volumes/moire_detector.py 0 11/8 0 5 11 from the root.
Remove the first center with python volumes/moire_detector.py 0 11/8 5 11.
Light drops from 72 to 0 and YES becomes NO. The first arguments are dial
positions A and B in sixteenths of a cycle. Remaining integers are centers.
Each center c opens bins -c-1 and -c modulo 16. Overlaps transmit once.
The only decision is light above 4208/129 of 260 units. Both gratings are
1/16 open. Copy positions encode the desired relation. This is a geometric
compiler and an externally designed threshold. No training or hardware claim.

Replay python volumes/check_moire_detector.py. Direct subpixel enumeration
confirmed all four boundary witnesses and 64 asymmetric cases including
moving all three copies one step. See volumes/results/moire_detector.txt.
Earlier runs in order are moire_copy.py, moire_union.py and moire_limit.py
under volumes with matching JSON or text under volumes/results. All 65536
subsets passed on 256 pairs at zero and both quarter shifts at threshold 50.
These are 2206 distinct truth tables. The stronger threshold follows below.

### Why copies work

Measure position x in bins. The grating phases are 64x+A and 65x+B modulo
16. Both must lie in [0,1). Write B=A+d+j with d integer. Set z=x+d wrapped
near zero. Light needs |z+j|<1. First take 0<=j<1. Only bins -2,-1,0
in z can light up. A desired center at d or d+/-1 includes at least one of
bins -1,0. With none of these centers only bin -2 can leak, however many
holes are added. Reflection x -> -x and A,B -> 1-A,1-B handles negative j.

For z>=0 set t=64(1-j). On stripe k let u=16k-A. Then 64z must lie
between max(0,u) and (t+64u)/65. Thus in 4160 units per bin, bin 0 gets
F(t,A) = sum over k of max(0,min(t-u,t+64u)). Terms outside k=0..5
vanish. Bin -1 contains the reflected segment z in [-1,-j] of length
1-j with the same formula at a translated phase (substitute -j-z for z).
So its lower bound is also min F. Reflecting z to -1-z gives bin -2
exactly F(64j,1-A). All phases wrap modulo 16. The extrema occur at
u=0,t,-t/64 or the phase seam because each piece is affine. F increases
with t. A single hole at one edge attains each bound.

At j=49/129 the minimum yes and maximum no coincide at 4208/129.
At smaller j the positive bound is strictly higher and leakage strictly
lower (at the crossing each phase has active terms with positive slopes).
For center 0 take d=1,A=80/129 and d=-2,A=1. Both give exactly that
light. This proves the open limit for a shared scalar threshold on this
geometry, even for one copy. It does not bound other optical designs.
The first 50-unit threshold failed at 49/195. Reopen for physical noise,
different stripe widths or a requirement to learn the copy locations.


