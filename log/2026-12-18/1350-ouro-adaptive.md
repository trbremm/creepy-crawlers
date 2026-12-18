# Does the receiver need to keep its longest history open?

Lab 314 at 3ee8a684. Prior 1332 and Oppenheimer show clean four-symbol
streams needed eight frames on some moving bridges and failed weak
repeats. Reuse the isolated live Voice stream, Mendel births and ridge
readout of ouroboros.sync. Lookup L29 separates gain from lag, L33
separates selection from testing. Pandora ask river returned the same
supplier. Synthetic input only.

Predict denser traffic with weak pulses selects more history or lower
threshold, then clean signals permit release. A sustained short-history
tie with identical sensitivity would favor a simpler static receiver.
Compare fixed depth at matched thresholds, silence after an isolated
pulse, swapped order and identical tests after state restore. Count
extra emissions and misses as well as total edit cost. Fresh test
orders and gaps must never reach practice.

## Task force and design

Independent signal advice proposed charging for history, two successive
practice votes and echo cancellation. Project advice challenged extra
parameters and idle buffers. After exchange they requested matched
omissions, threshold-only adaptation and equal cost. After the first
results both warned dropping velocity or displacement entirely loses
information. The independent reviewer suggested spaced taps. The
project reviewer suggested mixed coordinates and counting transition
delay. No echo cancellation implemented. Matched omissions directly
test whether an isolated tail retriggers the chosen receiver.

Run `python -B -m ouroboros.adaptive` with the same prerequisites as
[the prior stream test](1332-ouro-sync.md). Turing source 7a18d9cd
must be available locally. Compare parsed [rows](../../ouroboros/adaptive.jsonl).
The original sync replay still matched exactly. No private data or
model calls. This is a developmental selection scaffold around live
Voice fields. The supplied rule evaluates candidate filters during
practice, not autonomous cellular growth. It sees complete target
strings after prediction. It never uses the sender clock or gain for
selection. Four physical symbols. One isolated clip fits each port.
No language retention test here.

Per layout and seam, two blocks of six 24-symbol practice strings
precede eight fresh 64-symbol strings in each phase. Easy means full
strength at gaps 14–21. Difficult means alternate quarter strength
with full at gaps 4–8. Select minimum total Levenshtein edits plus
0.1 per frame, changing only when two votes agree. Candidate depths
4 and 8, thresholds 0.5, 0.2 and 0.1, ties prefer the higher threshold.
Only full 54-coordinate readers compete. Frozen tests also replay a
JSON copy of selected coefficients and history. Each string starts
from rest. No persistent cross-string wave or independent process
restore of this controller is claimed.

All three moving layouts chose 4 at 0.5, 8 at 0.1, 4 at 0.5.
Both easy exams were perfect. Difficult strings had 71 edits on 1536
symbols, only 5/24 strings exact. Recalibrating four alone chose 0.2
and cost 570 edits. At 0.1 four frames cost 1073. Eight frames at
0.2 cost 381. The chosen difficult setting got 71/72 weak repeats
and 72/72 matching omissions (12 unique omissions replicated at six
gaps). Original four at 0.5 got 0 repeats. Fixed springs at four
frames and 0.2 solved all three phases. The three seeds change
locations, not message content. These are exploratory leads.

## Online control

Fresh identical replays, now count the cost of changing. Each of 16
blocks contains four 48-symbol streams. Traffic changes at zero-based
blocks 3, 8 and 12, unknown to selection. Each block is scored with
the preceding choice before its labels are used. All moving layouts
switch after two blocks at 5, 10 and 14. Over 9216 symbols in 192
streams, the adaptive reader incurred 1308 edits, 89 exact streams.
The four-only threshold learner incurred 2201. The eight-only threshold
learner incurred 1312. Leaving eight at 0.1 throughout cost only 322.
This fixed operating point is a diagnostic comparison, not a separately
validated optimum. Fixed springs with constant four at 0.2 cost one edit.

The adaptive choice used eight frames in 21/48 blocks, averaging 5.75
active frames. This counts only the selected reader. Four frames store
216 input values and 864 coefficients. Eight store 432 and 1728.
Actual practice keeps both sets of weights, replays both histories and
compares three thresholds each. No overall RAM or compute saving is
established. Frames are released at string boundaries. Switching chooses
how much to allocate next, not pruning a live genome.

Equal coefficient controls with independently retuned thresholds on
the same moving traces: eight frames of 27 mixed displacement and
velocity values incurred 2610 edits. Four full samples at lags 0,2,5,7
incurred 1964. The latter still needs the eight-frame buffer. Information
lost by projection matters. Nothing singles out a unique delay span.

## Shorter feedback interval after observing switching cost

Fresh 64 streams per layout at the same change positions measured in
symbols. Predict each stream before receiving its ordered labels.
In the fast array the three entries of used correspond to the first
three rows below. New rows reproduced all earlier measurements exactly.

| Moving seam | Edits /9216 symbols | Exact /192 streams | Eight frames /192 |
| --- | ---: | ---: | ---: |
| Two votes of four streams |1305|82|84|
| Two votes of one stream |529|98|102|
| One vote of one stream |395|102|105|
| Always eight at 0.1 |322|67|192|
| Always four at 0.2 |2033|21|0|

Single-stream voting responds faster, at the risk of switching after
a noisy example. It averaged 6.1875 active frames, but incurred 73
more edits than continuous high sensitivity. This is a trade between
whole messages and individual symbols. The simple fixed spring at
four frames and threshold 0.2 gave 192/192, zero edits on this batch.
Use it as the reference. No advantage for moving seams or a claim that
the organism chooses when feedback arrives. Next test an unlabeled
change interval, noise and intermittent feedback before scaling.
