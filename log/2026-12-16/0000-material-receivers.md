## 2026-12-16 — Material receivers and a yielding capsule

Prediction. After repeated loading, an identical weak reverse pulse should cross zero on a fresh receiver and fail on at least one previously loaded point. Check after quiet time as well, to separate transient bend from persistent rest. Changing the sampled source should change the local response. Preserve recorded answers. On the capsule expect a residual sideways displacement with unchanged mesh volume after releasing a sustained press. Clearing must restore the original equilibrium.

[Open the toys](../../docs/journal/index.html#material-3) · [Implementation notes](../../hyper_shelf/TOYS.md) · [Browser tests](../../hyper_shelf/check_receivers.py)

## What reversed

The first lattice frame loaded the same 96 values twice for 12 updates each. After 40 quiet updates a single opposing quarter-strength pulse reversed 53 of the 96 loaded sites. After clearing, the same pulse reversed all 96. A second run zeroed only the rest shift after every 10 ms substep, keeping bend and delayed packets. All 96 reversed in that condition too. Plastic rest accounts for the persistence in this probe. The initial ring approximation gave 55 reversals before I used the lattice coordinates. Changing the displayed property changed the measured response.

The two-twist and straight rail layouts changed only the middle sign on the three-site load. The router's blank first frame gave no drive, so its test steps once. In the opening sheared-skin trial all three sites reversed even with material connected. Contact fractions were low. The hopper probe now uses stored spring charge and head sway, with the test at 13.4% of the run. The initial implementation sampled the range field in place of charge. These 20 tests exercise independent receivers on selected inputs. They give no evidence of improved behaviour in the original creatures.

## Direct effects

At X = 15 mm, the capsule tip moved 12.09 mm after holding for 24 updates. Release left 1.80 mm and another 40 quiet updates left 0.70 mm. Clear returned it to 0.00 mm. The relative mesh volume error stayed below 1e-10. The resting shear scale and 15 mm load normalization are design choices.

In the default twin trial the still target was struck at 2.065006 s on the original floor and 2.074019 s on the yielding one. Impulse changed from 0.165974 to 0.165087 N·s. Approaching, still and receding targets stayed aligned to within one millisecond after recalibrating on the same kind of fresh surface. Repeating the export after clear reproduced the impacts. The painted cave changed the visible afterglow on clear while paused and resumed with the light moving.

All 23 additions exercised on a local HTTP server in Chrome. Checked interaction, clear and meter bounds at 390 px, along with the shelf's 11 unit tests and the twin's six tests. No hardware run or new learned part.
