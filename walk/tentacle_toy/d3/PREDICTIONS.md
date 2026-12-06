# 3-D tentacle feeding: predictions written before running (2026-12-05 17:25)

Setup:
- Each joint gets two hinges (left/right and forward/back), with a muscle pair on each. Redesigned muscles; self-collision on; roof and floor solid.
- Hand-written brain in 3-D (Jacobian transpose, gravity comp, straighten 0.03).
- Balls drift along x at 0.3 m/s at depths y in [−0.8, 0.8] and heights 0.8–1.9 m; mouth at (0.75, 0, 1.45).
- 20 games of 60 s, seeds 101–120. Compared with the 2-D solid arm on the same seeds: 8 segments 298 eaten / 47 knocked away (score 204); 16 segments 208 / 48 (112).

Reach check (done before these predictions; 30 targets around the arm, hold 3 s):
- 8 segments: 27 of 30 within 10 cm (median 2.8–4.3 cm).
- 16 segments: 16 of 30; far targets fail (median 57 cm at 1.2–1.5 m).

Predictions:
1. 3-D eats less than 2-D on both lengths. Grabbing at depth is harder, and the drifting ball's depth must be matched. At least 20% fewer on 8 segments.
2. 3-D knocks fewer balls away than 2-D on 8 segments: the arm can pass around a ball instead of batting it.
3. 16 segments eat less than 8 in 3-D too.

## Results (17:35), 20 games of 60 s per length

| | eaten | knocked away | score | caught | 2-D solid arm, same seeds |
|---|---|---|---|---|---|
| 8 segments, 3-D | 175 | 31 | 113 | 777 | 298 / 47 / 204 |
| 16 segments, 3-D | 113 | 6 | 101 | 541 | 208 / 48 / 112 |

1. **Held.** 3-D eats 41% less on 8 segments and 46% less on 16.
2. **Held.** Knocked away 31 vs 47 on 8 segments (6 vs 48 on 16).
3. **Held.**

Reading:
- Catching is not the problem (777 catches on 8 segments), holding is: only 23% of catches end in the mouth.
- The arm touches itself 0% of the time on 8 segments and 3.7% on 16, and never passes through.
- Speed: about 1 s (8 segments) and 2 s (16 segments) of computer time per 60 s game, fine for a browser.
