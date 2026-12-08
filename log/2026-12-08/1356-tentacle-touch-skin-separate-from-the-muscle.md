## 2026-12-08 13:56 — Tentacle touch skin separate from the muscle segments: design and predictions (before the boards)



**Owner** (project chat, 13:49): "What if we had separate tact organs from the muscle segments on the tentacle? So that we could have more fine grained touch (more sensor cells than segments)". Approved ("Yes") the plan: a touch skin as its own ribbon, finer than the segments, joined to the bend chain through the field port.

**Starting point** (LOG 11:20, 12:11). The touch part has one cell per muscle segment (`tenttouch.py`: 16 pressure points per segment), so every arm size needs its own touch school and port head (8-segment school; 16-segment school for 12/16; 24 never trained). With the ES fine-tuned field-port bend cells (`tfield_bend_<s>_es_2_best`), held, port on at once (300 touches; receivers 1 / 2 / 3, mean of the 3 ring senders, from `tfield_boards_es_2_best.json`):
- 16 segments: designed field 93 / 90 / 91%; ring senders 84 / 82 / 81%.
- 24 segments: designed field 81 / 75 / 63%; ring senders 46 / 61 / 35%.
So the sender costs about 8 points on 16 and 20–40 points on 24. That gap is what a better skin can close. Beyond it the receiver is the limit: the skin cannot beat the designed field with this receiver.

**Design (`walk/tentskin.py`, new):**
- **Skin cells** every S metres along the arm, whatever the number of muscle segments. Trained at S = 2.0, 2.5 and 3.33 cm (80 / 64 / 48 cells over 1.6 m; 2.5 cm = 4 skin cells per segment of the 16-segment arm, 6 per segment of the 24-segment arm). Each cell reads 4 pressure points per side over its own patch: the elastic skin of `tenttouch.py`, sampled at any place (the object's shape is a distance function), same double press, same noise.
- **One shared GRU cell** (32 states), messages from its two neighbours each tick, and its own spacing as an input (a body fact, like the bend cell's segment length). 10,096 numbers.
- **Its port:** each skin cell drives a ring of 16 points (activities tanh, learned angles, as `tentfield.RingHead`). The ring's field, with no trained read-out, is trained by gradient to say (side × spot, 0) at the cell's own place (the "dip" code, spot 0.1 m wide, in metres). 1,500 touches per spacing, anywhere on 0.2–1.2 m; 2,500 steps; 3 seeds.
- **Skin to muscles (hand-written, geometric, like the port slice):** muscle segment k reads the skin's field at its own centre, linearly interpolated between the two nearest skin cells; the port slice writes it as the segment's clean ring.
- **Receivers:** the 3 ES fine-tuned field-port bend cells, unchanged.
- **Boards:** 3 skins × 3 receivers, 300 test touches (same touches and seeds as LOG 11:20 / 12:11), 8 / 12 / 16 / 24 segments, port at once; 16 and 24 also 0.4 s late, and with the skin laid at 1.25 cm (128 cells) and 5 cm (32 cells), densities never trained. Controls on 16: zero field; the skin's field from another touch (shuffled).
- **Skin quality** (no arm): peak of the arrow within 5 / 10 cm of the touch, side right; spacings 1.25 to 8 cm.

**Predictions:**
- **K1 (skin).** At the trained spacings the arrow peaks within 10 cm of the touch on ≥ 95% and the side is right on ≥ 97%, every seed.
- **K2 (16 segments, at once).** Skin + fine-tuned receiver within 4 points of that receiver's designed-field score (93 / 90 / 91), in 2 of 3 receivers (9-pair means). That is ≥ 5 points above the ring senders.
- **K3 (24 segments, at once).** Within 10 points of the designed field (81 / 75 / 63) for every receiver, and ≥ 15 points above the ring senders (46 / 61 / 35) in 2 of 3. One skin, no part trained on 24.
- **K4 (one skin for all arms).** On 8 and 12 segments, within 5 points of the designed field, every receiver.
- **K5 (density).** Laid at 1.25 cm and at 5 cm, on 16 segments at once, within 5 points of the same skin at 2.5 cm, in 2 of 3 skins. 1.25 cm is the riskier: each cell's patch is half the smallest trained, and messages need twice the hops for the same distance.
- **K6 (controls).** Zero field ≤ 1%; shuffled ≤ 15% (a grab at the wrong place sometimes still holds a big object).

Training started 13:53 (cloud, 3 processes).
