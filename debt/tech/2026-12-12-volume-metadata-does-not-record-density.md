# Volume metadata does not record density-averaged links for 130 parts

Kind: tech
Opened: 2026-12-12 20:34 by claude
Area: density

## Owed
`volumes/shelves.py` now reads a `links` tag for each volume from the metadata's `rule` and `runtime` fields: 191 averaged, 3 summed (relay `norm=False` control), 130 not recorded. Some "not recorded" parts were schooled with averaged links according to their school's docstring (commit, hold, override from `library/commit.py`; antscan), others are the old summed parts kept on purpose (seek, angle, leg, wave invert; CLAUDE.md). The metadata alone cannot tell them apart, so the density rule cannot be checked from the shelf.

Jobs with no record: gear 35, antenna 9, gap 9, seek 9, leg 6, nangle 6, and three each for angle, bearing, commit, sum, habituation (three variants), startle, hold, mult, override, relay, steer, tentacle bend/touch/touch_n16, body, invert; antscan 2.

## Done when
Each of these checkpoints' JSON records its links (`"rule"` text naming averaged or summed), checked against the school script that made it, and the count of "not recorded" on the parts page is 0. No retraining is needed.

## Thread
### 2026-12-12 20:34 · claude · open

