## 2026-12-09 13:45 — Field fin cell: design and predictions


Owner 12-09 13:45 "do that" (after the integration pass, log 11:29): the fish loses ~10 of 31 food/min at ½x, and the control FINM=1
showed the fin cells (old 16-point parts, thinned at ½x) cost twice what the chains do. Convert the fin cell to a field part.

Design: `water/finschool.py FIELD=1` uses `fieldpart.FieldPart(SEED)` (H=3, 1 sheet) in place of the 16-point Part; strips are
`CloudStrip` (even field slices, resampled cloud, averaged links). Same two stages, same teacher, same densities (MS ½x-3x), same bars:
- STAGE=sup (2,000 steps): teacher 0.75 (y - 0.3 s) one tick late -> `fin_sup_field_s<seed>`; bar RMSE <= 0.10 at 1x-3x.
- STAGE=es (100 gens, σ .005, lr .002, from the sup part) in the water -> `fin_es_field_s<seed>`; bar course speed >= 0.9 x hand glue at 1x-3x.
Seeds 1-3. Then the fish in the pond (`density_day.py`, fresh worlds 5000-5003 and new worlds 6000-6003, 3 mixes x 4 worlds per fin seed,
½x-3x) against fin_es_s1-3.

Predictions: sup RMSE at ½x drops from .14-.27 to <= .08 (as the field adder did), 1x-3x about as before (.013-.043);
ES course speed at ½x >= 4.3 m/s (16-point fin 3.71-4.06); fish ½x >= 25 food/min (FINM=1 control: 24.3-26.5), 1x-3x within 1.5 of fin_es.
Risk: the field form lost precision for seek (a cell); the fin's job is a linear map, closer to the adder, so I expect it to hold.
