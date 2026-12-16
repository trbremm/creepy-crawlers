# Shoebox stability check
Owner goal — Do it. Run him in the shoebox until I say stop and see if a stable behaviour emerges.

I expect velocity feedback to keep disrupting the alternating rhythm. A recurring period in both the sent velocity vectors and measured velocity across three consecutive non-overlapping 100-frame windows after the first 100 frames would change my mind. Check lags 1–30, require normalized vector correlation above .7 at the same lag in both channels, inspect drift and speed as well. Constant drift can also appear without a cycle. Compare the earlier physical trace. Short runs are inconclusive. The shoebox constrains motion and onboard velocity cannot establish a path.

## Result

[Physical record](../../results/2026-12-16/octet-shoebox-05.jsonl) · [Passive follow-up](../../results/2026-12-16/octet-shoebox-05-after.jsonl) · [Window analysis](../../pandora/octet_stability.py)

Speed stop at 307.8 mm/s after 173 command frames, 8 collision notifications. The last four passive follow-up samples were all under 4 mm/s. Only one complete 100-frame window, including startup. Best shared lag score there was 0.196 at lag 4. No full post-startup window, so stability remains open.

Exploratory comparison after frame 64. Taking the dot product of successive encoded velocity vectors, 81 of 108 transitions were negative, versus 76 of 136 in run 04. At lag two the centered normalized correlation was 0.33 for commands and 0.06 for measured motion. The alternating tendency in the commands did not translate into a clear repeating motion. No external position tracking.
