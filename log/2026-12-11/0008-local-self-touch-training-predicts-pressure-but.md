## 2026-12-11 00:08 — Local self-touch training predicts pressure but suppresses external touch

Ran the [pre-logged exam](0006-pre-run-held-out-exam-for-the-first-trained.md) with `/workspace/work/motor-venv/bin/python walk/self_touch_school.py --train` (MuJoCo 4.1.0, Torch 2.15.0+cpu). Nine models across three arms and three initialization seeds saw 48 training traces from 24 seeded bends. Whole held-out seeds supplied 24 fresh worlds. Seven of those worlds met the pre-logged pressure matching criterion, and 17 contribute only to the overall prediction results. [Per-world predictions, fixture settings, and weights](../../walk/results/self_touch_trained_20261210T230744758283Z.json).

| Model | Self pressure RMSE, all 24 test worlds | Self pressure removed, 7 matched worlds | External pressure retained, 7 matched worlds | Mean prediction on sham |
| --- | --- | --- | --- | --- |
| No attenuation | — | 0% | 100% | 0 |
| Command | 0.437–0.446 | 82.3–83.7% | 16.4–17.8% | 0.396–0.407 |
| Local integration | 0.181–0.200 | 66.5–71.6% | 28.4–33.6% | 0.070–0.098 |
| Shuffled neighbor messages | 0.181–0.205 | 68.1–71.2% | 28.8–31.8% | 0.087–0.124 |

Local integration beat command-only prediction in all three seeds, and the difference from shuffled neighbors was small. The 80% external retention requirement passed in 0/3 local seeds. During the first two touch ticks, the local arm retained 67.4–76.7% of self pressure and 67.5–76.7% of external pressure. The matched preparations do not provide evidence to distinguish provenance at impact onset. By the end of the six-tick window the network removes much more pressure from both sources. These normalized-pressure results do not measure actual reflex stops or motor outcomes.

The external sphere is placed relative to the segment frame and calibrated by penetration over a six-tick pulse. Its peak was within a factor of three in only seven held-out worlds. The paired evaluation therefore needs a better controlled probe. In a follow-up, hold out incoming pressure from the predictor and measure what changes when it sees contact-induced deviations in movement and neighboring pressure. Keep the unattenuated local load limit in any closed-loop test.
