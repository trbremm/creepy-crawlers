# Crossing two neighbourhoods

[Prediction](../log/2026-12-16/0000-neighbour-interference.md) · [Recipe](../mendel/crossing.py) · [Field](../volumes/crossing.py) · [Pandora](../pandora/crossing.py) · [Results](crossing/results.json) · [Necessity audit](crossing_audit.py)

## One bridge neither side could supply alone

Movement line 0, feedback world 45802, draw 1 (zero based). Each address is (material row, structural column).

    A (2,5) → (0,5) (2,6) (3,5)     supplies column 5
    B (0,0) → (2,0) (3,0) (5,0)     supplies row 5
                              ↓
                           (5,5)

The explorer had never tried (5,5). It combines fine contacts with full retention and a first harmonic relative to drift. The judge chose it. Error on the other eleven worlds was 10.790 mm/s² versus 12.819 with a uniform eligible sixth trial. This example was picked after scoring. Another proposal already in the panel would have reached 9.706 in hindsight.

## Test

Replay each [learned graph](NEIGHBOURS.md) and its first five proposals. Pick the best of those five as A and the best other active site without an edge in either direction to A as B. Each emits two fields, the counts of outgoing neighbours per material row R and per structural column C. At each eligible address combine them as R_A C_B + R_B C_A. This is the cross term of superposed coordinate signals up to scale. The factorization and product rule are designed. This is an analogy to interference without oscillators or an independent demonstration of optical moiré.

Reserve the sixth proposal for a maximum, breaking ties in a shared random order. Exclude the five candidates and outgoing neighbours of either source. In the stricter run exclude all recipes previously tested by that explorer. Uniform eligible fallback applies for a missing source or zero peak. If no eligible recipe exists use any unused one and count no discovery. None of the fallback cases count as active. Use the same equal-weight judge as before. No exam information enters search.

Controls use the same eligibility mask for a single neighbourhood's own row-column product, the sum of the four squared fields with the cross terms removed, the previously relabelled graph and uniform selection. The original search and the direct-neighbour arm are unrestricted references. There are 1,536 motion panels and 384 memory panels across eight lines. Repeated panels share worlds, graphs and candidates. These are exploratory archived replays.

## Final selected error in mm/s²

| Sixth proposal | Motion outside | Motion unseen | Memory outside | Memory unseen |
|---|---:|---:|---:|---:|
| Cross | 10.310 | 10.238 | 20.412 | 20.492 |
| Stronger source alone | 10.174 | 10.231 | 20.492 | 20.431 |
| Squared fields without cross | 10.325 | 10.316 | 20.466 | 20.434 |
| Uniform eligible | 10.358 | 10.326 | 20.481 | 20.447 |
| Relabelled graph | 10.444 | 10.340 | 20.474 | 20.416 |
| Direct neighbour | 10.220 | 10.220 | 20.447 | 20.447 |
| Original search | 10.200 | 10.200 | 20.426 | 20.426 |

Only memory outside both neighbourhoods cleared all four declared controls on average. Its advantage disappeared under the never-visited restriction. The original search was stronger on movement. The result supports generating a candidate and leaves sustained improvement open.

## A stricter post-test check

Count a hit as requiring both neighbourhoods only if neither neighbourhood independently has both the row and column in its outgoing set. This checks support under the supplied rule. A random draw could still land there.

| Requirement | Motion outside | Motion unseen | Memory outside | Memory unseen |
|---|---:|---:|---:|---:|
| Positive cross peak | 1395 | 1312 | 338 | 158 |
| Both sources necessary | 747 | 733 | 112 | 77 |
| Necessary and chosen | 128 | 170 | 25 | 14 |

The 1,312 active unseen movement proposals covered 29 distinct recipe addresses. The 158 memory proposals covered 10. Newness is local to the explorer. No new links were written during this test. Test whether a useful bridge grows its own persistent neighbourhood by allowing a later round to incorporate the new observation and then cutting that one observation in a matched replay.

    python -m pandora verify frankenbolt-horizon/crossing
    python frankenbolt-horizon/crossing_audit.py
