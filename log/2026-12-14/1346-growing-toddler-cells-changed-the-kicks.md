## 2026-12-14 13:46 — Growing toddler cells changed the kicks


Three 30 s default pairs and passive controls saved in biped/results/nursery_pairs.json.
Growing 5/6/6 vs founders 4/8/11, passive 0 each. All first births in a
foot, each toddler lifts only one side. Before follow-up, predict first
birth will move out of the feet in at least two seeds if only the direct
touch contribution to growth is cut. Preserve touch in neural activity.
Run the same three seeds, compare trajectory before first division.

[Replay 47](../../biped/results/nursery_47.gif) at 18.7 s. 92 cells,
right foot 33.42 N, left unloaded during a lift from 18.36 to 19.26 s.
Gold founders, turquoise daughters, radius increases with absolute activity.
Two spring straps do much of the supporting. This is assisted play,
with no evidence of acquired balance, directed travel or anatomical growth.

[Code](../../biped/toddler_nursery.py) · [Prediction and pilot](1344-growing-cells-in-a-toddler-play-harness.md) ·
[Main runs](../../biped/results/nursery_pairs.json) · [Pressure control](../../biped/results/nursery_no_feed.json)

~~~powershell
python -m pandora run biped/toddler_nursery.py --compare --out fresh.json
python -m pandora run biped/toddler_nursery.py --seed 47 --gif fresh.gif
~~~

MuJoCo 3.3.7 and NumPy, Pillow for rendering. Try --support 350 to
soften each strap from 500 N/m. Body starts upright, joints gain rest springs
and doubled damping, chest hangs from two fixed anchors. No pose resets,
phase inputs or step targets. Physics 500 Hz, cells and event checks 50 Hz,
replay and samples 10 Hz. Each segment starts with one random receptor and
signal generator. Each actuated segment uses its founder with random joint
polarities as the motor interface. Daughters inherit perturbed response
weights and send distance-weighted messages in the same or adjacent segments.
Activity, local speed and contact pay for division up to 12 per segment.
These are designed rules. No training or fitness selection.

| Seed | Founders only | With growth | Final cells | First birth | Without direct touch feeding |
|---|---|---|---|---|---|
| 11 | LRLR | RRRRR | 129 | L foot 3.28 s | head 4.50 s |
| 29 | L x 8 | L x 6 | 127 | L foot 2.94 s | L foot 4.70 s |
| 47 | LLRRLLRRRLL | L x 6 | 137 | R foot 2.34 s | L thigh 4.64 s |

Each letter is a loaded foot clearing 8 mm and loading again above 10 N.
Passive motor cut gave zero events (one identical mechanical control).
Removing only daughter messages at fixed state changed a motor command by
up to 6.53%, 7.03%, 9.50% of range respectively. Growth reached the motors
but failed the predicted increase in returns in two of three seeds.
Direct touch feeding advanced all three first births and changed the site in
two. Touch still enters activity in that comparison. Pandora repeat matched
all 12 records exactly, including matching samples across active variants
before first division. Next separate side preference inherited from the
random motor wiring from reinforcement by local growth. Exchange the
physical sides while carrying each lineage's wiring and noise with it.
