## 2026-12-13 09:54 — Compiler takes the wave relay cord and the pulse stretcher


**What.** Two parts merged on 12-13 now compile, through the chain assemblies and taps from PR 272. Both boards stay in `volumes/held/`, because the gate refuses parts that are not ready.

- **Two-want cord** (`volumes/held/twowant_cord.json`): 12 slices of `wrelay_avg_s2` as one strip (`volumes/assemblies/wrelay_cord12_s{1,2,3}.json`, the three fish brains). The input is the previous tick's modulated head G (s c(t) + v c(t-4)); the outputs are what each of the 12 joints hears. Against water/finschool.py `DChain` at 1x in float64, driven by a steer and a vigour that both switch: max |diff| < 1e-12 over 160 ticks (test_strip). verify 1.1e-16, native 2.2e-16. The clock, wave chain and demodulator (product, 16-tick mean, divide) are hand scaffolds in water/twowant.py and stay in the body. Compiling them would need two new exact ops, a product and a moving mean.
- **Pulse stretcher** (`volumes/held/stretch.json`): a 6-slice relay line (`relay_avg_s2`, ready; `volumes/assemblies/stretch_line6.json`). The front half minus the back half comes from taps, `plus` and `scale -1`, and is clamped to [0, 1] with `shift_dip`/`clip_dip`. A compare part (`compare_g4_avg_s2`, gain 4, not ready) then tests whether d > theta, and `u = (s + 1)/2`. Theta is a board input (0.2 in the school), so a toy can turn it. Against library/stretch.py `Stretcher` at 1x in float64, with 12 random events in 300 ticks: max |diff| 2.8e-16, and 21 ticks lit at ≥ .7. verify 3.1e-16, native 5.6e-16.

**What this does not show.** These are exact replays at 1x, one placement each. Neither part's density or live claims are re-tested here: wrelay is a pool lead (debt/pool/2026-12-13-a-relay-schooled-on-waves-wrelay-avg-s1-4.md), and the stretcher's results are in LOG 2026-12-13 01:30. The meal burst (two stretchers around a delay line plus the ring memory bit) is not compiled. It needs a delay line and the ring bit as parts, and it lost on the dial anyway.

Held list: libbug_cord, libbug_clock, twowant_cord, stretch. Verifying either pool lead (field relay, wave relay) or the compare part would let one of them into boards/.
