## 2026-12-08 23:32 — Water creatures: design and predictions

Owner (22:28): "Let's make water creatures? Fish, crabs, octupi". Standing guidance (22:31): mini skill schools that compound.

**Design** (new folder `water/`):
- `water/water.py`: drag-only water (resistive force theory: drag across a piece CN = 1, along it CT = 0.35, no inertia; each tick the
  body takes the velocity at which drag forces and moments cancel). One solver for every body: a head plus chains of pieces on anchors.
  Kinematic muscles (the brain sets each joint's bend). Pond = the bug's 20 m disc, 10 food, eaten within 1.5 m of the nose, 60 s.
- `water/fish.py`: fish = shelf clock ring (wave_invert, n 7, period 16) -> wave chain (wave_body_avg_s2) -> a muscle per joint;
  eye ring -> bearing -> steer (shelf, 3 seeds) -> cord (relay_avg_s3) -> steer per joint. Muscle = hand glue (bend 0.4 y - 0.12 s) or a fin cell.
- `water/finschool.py`: the one new mini school, the **fin cell** [F(y, s), P, P] (averaged links, density 0.5-3x per batch):
  stage sup = the hand glue as a teacher (one tick late); stage es = evolution strategies in the water on a turning heading course.
- Octopus = eight fish tails on one head (same wave chain and fin cells per arm; left arms hear (y, s) through a half turn).
- Crab = the shelf bug's legs on a body turned across (sideways walking), claws from shelf parts if possible.

**Predictions** (written before the fin runs):
1. Fin sup: RMSE <= 0.1 at 1x-3x in 3/3 seeds (a linear mix is easy), weaker at ½x as every averaged part.
2. Fin es: beats its sup start on the course by 5-20% in at least 2/3 seeds, mostly by a larger bend (more thrust), and stays within 10% of the hand glue at 2x-3x.
3. Octopus with eight fish tails swims and steers, slower per metre of body than the fish (arms in a fan push partly sideways and cancel).
4. Crab walks sideways at the bug's speed (same legs, same physics), no new part needed.

**First check (no training)**: `python water/fish.py 3 3`: hand twin (hand wave + crude argmax seek) 16.3 food/min, shelf fish with hand
glue 30.0 / 32.7 / 29.0 (seer seeds 1-3, 3 worlds each). The shelf eye + steer beat my crude hand seek; the hand twin is not a strong bar.
Hand-glue course speed (`STAGE=test PARTS=hand`): 3.29 / 4.13 / 3.88 / 3.76 m/s at density ½x / 1x / 2x / 3x of the averaged wave and cord parts (clock stays 1x).
