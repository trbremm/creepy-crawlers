# Where does Cajal look during a free swim?

> Omg yes! Let’s have Cajal investigate the Kraken while he swims on his own and see what he discovers without us telling him where to look 🕺

Prediction at 25abfdc3. Lookup cajal curiosity returned L231. Reuse the Cajal v2 wave probe and Mendel adaptive genome from the paired bench. Its calibration depended on supplied labels. Start fresh here, use unsigned excursions instead. Eight parallel binary choices address all 256 cells through a private random permutation. The instrument supplies one incentive, a range above .25 in the next ten ticks returns +1, otherwise zero. No advice on location, timing or relevance to action. I expect more such windows than random late in exploration and during frozen testing. Shared credit could lock onto a lucky address, or a changing ocean could defeat this prediction. Compare with equal-budget uniform sampling, frozen learners and all-address prevalence. Inspect the most visited blind address on later data for persistence and periodicity. Intelligibility requires separating those retrospective measurements from Cajal's own choices.

Follow-up prediction after 11, 29 and 47 all preferred lobe 5 and their later traces peaked at lag 25 or 26. Check twelve new maps and circuit groups 61 through 72 on the identical swim. I suspect this convergence will weaken to fewer than six of twelve. Count the activity reward opportunity per lobe and how many cells show this peak across all lobes. Compare a different start by rotating food .37 radians for the original three observers. Only the initial run suggested the lobe and period.

## What the instrument could do

Pandora develops eight fresh v2 Mendel boards per observer, seeds 100 times the observer number plus zero through seven. Each shared reward reaches all eight circuits. Each circuit's probe pulse chooses a bit, their concatenation selects one scrambled socket before the next ten 20 ms updates. The report pulse receives the selected range. Only the probe bank affects addresses. The report choice is unused. Cajal has no arm labels, adjacent-cell hints, preset favourite, answer key or target period. This supplies a preference for excursions, a window and a measurement, leaving the location up to the wave circuits. It can reward noise or saturation swings too.

The original regulated seed 11 Kraken swims in MuJoCo for 56 simulated seconds without hand input. He receives no signals from the observers. Network APIs are blocked in the runner. Compare the SHA256 of the entire final saved swimmer against a separate unobserved swim. No meals in either layout. This tests where an instrument looks during motion, without claiming improved foraging.

[Recorded choices](../../cajal/swim-first.json) store the actual socket map and three pairs per window (adaptive, never rewarded twin, uniform random), each a flat zero-based address and its measured range. Divide by 32 and add one for the arm. Remainder is the zero-based cell. The first 180 windows provide feedback. Then checkpoint and restore between pulses at a trial boundary, check state equality, and observe 60 more windows without feedback. Rank by visits during those 60, breaking ties by lowest address. Record another 400 ticks without choices. Separately search each cell for its largest Pearson correlation against itself shifted 3 through 100 ticks, truncating to overlap. This is a descriptive lag search on eight seconds. Harmonics and slow variation can win. The period is the analyst's inference. Cajal has no frequency classifier.

## First observations

In the first 60 learning windows, adaptive / frozen / uniform found 80 / 68 / 66 changes out of 180. In the last 60 learning windows they found 129 / 53 / 56. Without feedback they found **127 / 68 / 63**. Observers 11, 29 and 47 returned to arm 5 cells 9, 11 and 27 respectively on 46, 51 and 48 of their 60 choices. Their later peaks were 25, 25 and 26 ticks (r .871, .874, .680). 151 cells peaked at 25 or 26, 147 of those above .6. Arm 5 had 32.4% qualifying windows over its cells in training, close to the others at 31.0 to 32.1%.

[Food rotated .37 radians](../../cajal/swim-rotate.json) from reset, same observers and maps. Without feedback 102 / 56 / 44. Favourites became arm 7 cell 25, arm 5 cell 3 and arm 5 cell 27. All peaked at 24 ticks, as did 191 of 256 cells. No cell peaked at 25 or 26. The rhythm is widely available. Neither synchrony nor the origin of the rhythm follows from a common lag.

## Does arm 5 keep winning?

[New maps and circuit seeds](../../cajal/swim-more.json) on the same body trajectory. Four of twelve favoured arm 5, three arm 6, two arm 4, one each arms 1, 3 and 7. The initial unanimity weakened as predicted. In the first 60 learning windows the counts were 292 / 232 / 248. Late learning gave 513 / 244 / 220. In the no-feedback period 542 / 297 / 256 of 720 windows qualified. Every adaptive observer beat both its controls. Eleven of twelve favourites had a later peak at 25 ticks, but so did nine frozen favourites and seven uniform favourites with the same low-address tie break. The shared pulse is easy to stumble on. These groups reuse one trajectory, so the count of windows overstates independent evidence. Changes in body movement, common drive and the sensor loop could all contribute. Do the favourite cells tell us anything about the *next* stroke beyond the pulse already visible in the body?

## Replay

From the repository root with Node 22 and Python 3.13, use binary-safe redirection. The optional silent movie uses Pillow, imageio-ffmpeg and Windows Segoe UI. Its tracking camera and brain grid use the existing Kraken film drawing conventions. It covers 0 to 6, 36 to 44 and 48 to 54 seconds at real time, every second update. The renderer replays the body, checks the final digest, all adaptive ranges and all later favourite traces. White rings locate choices and then favourites. The entire brain grid is for the audience.

~~~sh
python -m pandora.cajal_swim first > cajal/swim-first.json
python -m pandora.cajal_swim rotate > cajal/swim-rotate.json
python -m pandora.cajal_swim more > cajal/swim-more.json
python cajal/swim_report.py
python -m unittest cajal.test_swim cajal.test_river cajal.test_probe
python cajal/watch_film.py
~~~

[Film](../../cajal/watch.mp4) / [Phone chart](../../cajal/watch.png) / serve docs and open /kraken/phase.html#watch.
