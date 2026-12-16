## 2026-12-13 04:02 — Quiet toddler pitch feedback reverses its effect after landing

[Quiet prediction](0400-prediction-for-symmetric-pitch-from-toddler.md) · [Probe](../../biped/toddler_pitch_brace.py) · [Development and fresh trials](../../biped/results/toddler_pitch_brace.json)

No development trial held six seconds (17 conditions × 3 jitters). With positive rear feedback, symmetric shoulder pitch at +.003 rad/N had the latest worst posture violation. It uses palm sum minus knee sum relative to the .30–.50 s quiet mean, smoothed over .1 s and capped at .16 rad starting at 1.80 s. On 6471/6473/6477 and physical reflections, forward displacement at 3.40 s was 6.9–7.5 mm versus 29.6–32.6 mm disconnected and 145–162 mm reversed. First violation came at 4.982–5.146 s versus 3.818–3.868 s disconnected. All six still fell. In 6471 the pitch target reached its cap by 4.70 s as forward drift accelerated.

[Transfer prediction](0401-prediction-for-toddler-pitch-transfer-to-landing.md) · [Probe](../../biped/toddler_pitch_transfer.py) · [Live results](../../biped/results/toddler_pitch_transfer.json)

With the development quiet reference frozen at 11.342 N, adding the same pitch control to the landing worsened forward drift in all three fresh pairs at 2.60 s (10.6–13.9 mm versus 4.9–8.0 mm). Posture violation advanced by 388–1224 ms. Replacing only the rear difference with frozen field adder 1 placement 19 delayed that violation by 12–146 ms relative to the exact combination. All five conditions including quiet exact and frozen passed 6/6 at 3 s and 0/6 at 6 s. No switch to a new default. Timing, pressure arithmetic for pitch, gain, and motor targets remain reference scaffolds in this live simulation.

In 6491 at 2 s the quiet palm-minus-knee signal was +15.42 N and landing was −5.75 N. The shoulder corrections were +.011 and −.058 rad. A new footprint can change the neutral load. Next separate that offset from the response sign. Compare a reference sampled locally just after the shift ends against the quiet reference and no pitch in landing. Check whether pressure trends agree with actual drift before increasing gain. Claim remains open.

    python biped/toddler_pitch_brace.py --out biped/results/toddler_pitch_brace_repeat.json
    python biped/toddler_pitch_transfer.py --out biped/results/toddler_pitch_transfer_repeat.json
