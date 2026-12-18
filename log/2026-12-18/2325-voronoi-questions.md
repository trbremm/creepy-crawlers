# Which question crosses an answer boundary?

Exploratory prediction before scoring. Reuse 2143-kraken-arrivals and
kraken/results/arrival-v1/held.json. Lookup had no Voronoi supplier.
An external reader gets two remote speed differences and four possible
source joints. Choose the closest expected pair as the answer. Measure
Euclidean distance to the nearest competing Voronoi boundary. Expect
more errors near a boundary, and a higher net rescue rate by asking for
the remaining sensor on which those two sources differ most, versus
uniform choice, strongest expected response and a fixed spread policy.
Prioritize the closest quarter and compare equal-budget random allocation.
Use 20 ms as primary and 40, 80 and 160 ms as checks. A shuffled reading
should not preserve improvement. Keep failures even when accuracy rises.
No paired reading or calculated policy goes to the animal.

First pass. Equal margins occurred across masks, so break ties by a fixed
shuffle (362) before sorting. The closest quarter at 20 ms gained 299
net corrections from pair contrast versus 316 from fixed variance. The
direction reversed at 80 ms. Follow-up before scoring: freeze the original
two observations and the question selected at 20 ms. Compare receiving
that same channel at 20, 40, 80 and 160 ms, with time-matched prototypes.
Predict the 80 ms reading will improve the 20 ms net result. All actions
remain pending until 160 ms in this comparison. With an earlier deadline,
ignore replies arriving after commitment. This isolates the observation
time but does not estimate an animal's cost of waiting.

## Method

Run python kraken/voronoi.py and python kraken/voronoi_figure.py at the
repository root. [Figure](../../docs/kraken/voronoi.svg),
[example](../../kraken/results/voronoi-v1/example.json),
[results](../../kraken/results/voronoi-v1/scores.json). The PNG is a 1200
by 630 Edge rendering. Oppenheimer's Librarian lead concerns ordering
and does not supply a spatial metric. Used the original paired response
map in kraken/arrival_map.py instead.

Each layout fold trains on the opposite sign of the kick at 12 seconds
in the other two layouts, with sign reversed. Testing uses positive
kicks at 18 and 24 seconds in the withheld layout. Only 48 positive
physical trials across the three layouts. The initial reading is a pair
of speed differences from an undisturbed twin, in mrad/s. For each of
70 possible sets of four source joints, all six initial sensor pairs
come from the other four joints. Two sensors remain unread. Thus there
are 70 x 6 x 4 x 2 x 3 = 10,080 masked decisions per horizon. Masks
reuse trajectories and candidate sets give information. Do not count
them as 10,080 independent experiments.

Each source has a site p in the first two readings. The nearest site i
minimizes squared distance D. For competitor j compute
(D_j - D_i)/(2 ||p_j - p_i||), taking zero for coincident sites. The
smallest such value gives the distance to the edge of i's Voronoi cell.
The closest boundary need not point at the second closest site.
The question requests the unread channel with largest absolute predicted
difference between these two sources. Its reply z adds (z - z_i)^2
to each original distance squared. On the original plane these are power
cells with weights minus the squared residuals. The observation can stay
still while a boundary moves. The example is selected for clarity among
cases corrected by waiting. It does not represent their frequency.

Controls use the highest expected absolute response of the current
winner, greatest variance across all four candidates regardless of
the observation, uniform random choice averaged exactly, a sham reply
averaged across all four sources, or both readings. No privileged
channel information enters the contrast selection. Squared distances
give equal weight to all channels. Near means the lowest quarter of
margins in each fold, an offline budget decision using unlabeled ranks.

## Result

At 20 ms, errors from closest quarter outward were 1024, 464, 120 and
12 per 2520 masks. Initial accuracy 8460/10080. Asking for contrast in
the nearest quarter rescued 411 and spoiled 112, net +299. For the
same ask count assigned uniformly at random with that choice rule,
expected net gain was 393/4 = 98.25. For the same near cases, random
channel choice gave +292, strongest signal +290, fixed variance +316,
sham -453.5 and both channels +381. The geometric cue was stronger for
when to spend than which channel deserved it.

Keep both initial readings, the same near set and channel choice at
20 ms. Replace only the requested observation and its matching prototype
at the chosen time.

| Reply ms | Corrected | Spoiled | Net by held-out layout | Net |
|---:|---:|---:|---|---:|
|20|411|112|148 / 59 / 92|299|
|40|510|187|88 / 130 / 105|323|
|80|613|206|118 / 189 / 100|407|
|160|563|228|67 / 196 / 72|335|

The 80 ms advantage over immediate reading was concentrated in layout
one. In the farthest quarter a 160 ms reply rescued 4 and spoiled 53.
These are pending decisions evaluated offline, not live deadline trials.
The timing hypothesis followed inspection of the same corpus. Replicate
on fresh worlds before choosing a fixed wait. In the illustration the
four possible arms are 1, 3, 6, 7. Sensors 2 and 4 suggest 7. Asking arm
0 immediately retains 7. Its later reading selects 6, the actual source.

The animal did not receive these differences or choose a question.
The original physical and sensor labels, paired baseline, sites, metric
and policy remain external. A live test would require an internal baseline
and a local competition between answers. Compare a boundary-triggered
look to a yoked budget at equal deadlines. Withhold an answer until after
commitment to distinguish information from a mere delay effect.

Checks passed for numerical replay, score accounting, the figure's three
winners, lookup, pool, Pandora growth and the site build. Local Edge opened
the original swimmer, switched off learning and followed the journal link
to the new figure. No changes to the live controller.
