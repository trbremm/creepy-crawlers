## 2026-12-13 13:30 — Loop sieve and rain

#39. Can a volume sieve predictable input, pass useful surprise and guide learning? Fixed inputs only. Stop after frozen spatial and exact controls, fresh causal coding, rain and one discriminating follow-up. No creature or school claim.

Before replay. Blind dynamics/signal adviser expects one echo for a tap and more for feedback. Blind information/neuroscience adviser expects noise to survive and requires extra next-bit gain beyond the periodic stretches. Expect a matched half-turn to suppress repeated input but preserve omissions relative to equal attenuation. A phase shift or an equally good cut path would defeat a special loop claim. Calibrate lag on an impulse. Expect a second error reader to notice silence, but also to confuse steady activity with quiet. Hold values fixed and change the address. Charge all decoding choices.
Project adviser expects a clock in feedback and warns about transient gain. After exchange all require a cut control. Impulse scout memory/results/sieve_probe.txt peaks at delays 3,7,11 but the 7 chain still swings by .09 with no feedback. Extend zero drive with blank twin before interpreting echoes. Use n=8,16 and 9 mismatch, period 8, half-cycle inversion for period 16, across amplitudes. Direct same-step read feeds a one-tick adder.
Frozen observation before coding. At amplitude .30, n=8 relay_avg_s3+sum_avg_s1 raises wave RMS .212 to .263 while relay_dens_norm_s2+sum_avg_s2 lowers .229 to .145. First blank itself rings. Keep both. Predicted follow-up: compare exact tapped vs recirculated unit impulse and quiet blank, then fresh seeds 143,271,509. A causal bank fitted on the previous 128 bits should save on repetitions and adapt after switches but fail to pay for itself on fair noise. Two XOR delays should remove a mixture that neither alone can cancel. Compare fresh count tails after stationary rain against silence, biased rain and a steady high input. Expect a signed or level cue will be needed. Attention proxy ranks new repeating structure against noise by prospective savings.
Final bridge prediction. Exact delay subtraction can amplify the mixed signal before stage two cancels it. Fixed double XOR beat adaptation even across a switch. Blind reviewers limit claims to matched rejection and low-error detection. Project review points to return fidelity. Treasurer funds one final paired spatial replay. Predict the quieter assembly separates stopped rain from continued rain better with feedback cut. Compare both signs closed and cut. Score low residual energy on new covered windows after calibration on independent fair rain. A high constant is the rival. Reuse seed labels with a separate random stream. Stop there, no growth.

### What the join did

Run from the root with Python, NumPy and CPU Torch. Read the stored traces with `python memory/sieve_read.py`. Regenerate via `python memory/sieve_probe.py`, `python memory/sieve_volume.py`, `python memory/sieve_code.py`, `python memory/sieve_bridge.py`. JSON writers keep earlier runs and suffix new ones. Reader opens the originals in memory/results/sieve*. First volume attempt failed on a padding tuple, corrected before measurements.

A uses relay_avg_s3 and sum_avg_s1. B uses relay_dens_norm_s2 and sum_avg_s2. Both at nominal density, one placement each, no training. The frozen Strip supplies propagation and addition. A field port takes x only, wired through PT.turn half for negation. An open delay meets the present sample at a one-tick adder. Only the bridge closes the path, via an external signed half-gain write of the prior return alongside the new input. Eight slices give an eight-tick first comparison and nine ticks between further returns. This distinction matters.

RMS of last 64 of 192 ticks, cosine amplitude .30. Columns give the same adder with no return, then subtracting 8, 9 or 16, adding 8, or subtracting an exact delayed input at 8.

| assembly, period | straight | −8 | −9 | −16 | +8 | exact −8 |
|---|---:|---:|---:|---:|---:|---:|
| A 8 | .212 | .263 | .344 | .339 | .567 | .015 |
| B 8 | .229 | .145 | .246 | .225 | .510 | .008 |
| B 16 | .228 | .537 | .551 | .316 | .138 | .430 |

At the switch from 8 to 16 the preferred sign reverses. B noise rises .295 to .411 under subtraction. At .15 amplitude B wave falls only .117 to .108. Two turns restore plain exactly. Swapping signed inputs changes B wave .145 to .160. Moving the minus to the other arm gives .160 as well. Imperfect symmetry and gain, no universal rejection. The omission at tick 96 in B changes the output by −.26 at 97 and +.46 at 105 against its intact twin. The second spatial stage halves the input then subtracts a 16-tick copy. Its wave RMS is .234, worse than .145. No automatic abstraction.

B pulse minus blank at ticks 3,11,20,29 is .300,−.318,.001,0 cut and .300,−.318,.264,−.240 closed negative. Positive closure gives .301,.319,.272,.254. A already has −.113 at tick 20 cut. Late blank relay RMS .071 A and .009 B. Keep the paired blank check, which caught this confound. Compare [criticality](../2026-12-11/2312-mirrored-prediction-cancels-input-but-global.md) where strong feedback latched even on a match. We measured no Jacobian here.

In the exact linear control a tap produces two pulses, feedback produces successive signed powers of gain. Half decays, unity persists and 1.1 grows. No clipping required. A mistimed 9 tap and .765 straight gain have identical .541 wave RMS but peak omission changes 1 versus .765. Cancellation is ordinary interference. On the sum of period 8 and 13 waves each single difference amplifies RMS from .999 to 1.322 or 1.307. Both in sequence give 2.9e−14, replacing 13 by 12 gives .633. The first stage removed one component while increasing the other. The second can exploit that, without discovering either period.

### Rain

External histogram fitted on 2,048 windows per seed of 32 adjacent binary comparisons, low tail below .01. Across 3 × 512 fresh windows per condition it flagged 15 fair, 1,365 biased (.1), all dry and all high. Sliding over 33 post-change ticks gave 96 false alarms in 1,536 continuing episodes, 1,536 stops detected at median 14.5 ticks and 1,417 biases detected. Continuous monitoring changes the denominator. Sensor coverage is assumed.

Spatial test on separate draws of 0 or .30, change at 96, last 32 of 160 ticks. Threshold per path strictly below second-lowest energy among 192 independent training windows. Counts per 192 fresh cases (64 per seed).

| path | continuing | stopped | steady high |
|---|---:|---:|---:|
| A subtract cut | 2 | 192 | 0 |
| A subtract closed | 1 | 191 | 148 |
| B subtract cut | 1 | 192 | 192 |
| B subtract closed | 2 | 179 | 192 |
| B add cut | 3 | 192 | 0 |

B cut beat closure on stops but lost level. Post hoc requiring both cut paths quiet yielded 0/192/0 in each assembly. So did simply checking for 32 zero inputs. The trained parts did not learn weather. The histogram, energy, threshold and AND are external. No advantage for detecting silence over direct sensing here.

### When surprise pays

Separate exact binary control, three fresh 8,192-bit records per row. Previous block of 128 bits selects the minimum mismatch predictor, ties by bank order. Zero, copy 1/8/9/13, or XOR at 8,13,21 (two cascaded binary differences). First block predicts zero in adaptive mode. Charge a mode byte each, flag per block, literal fallback or eight-bit error count and fixed-width combination rank. All 180 round trips exact. Code length is blockwise, predictions causal, counts encoded after observation. Initial history zero, deterministic updates from decoded bits. No shelf weights used.

| source | zero | copy 8 | copy 13 | double | adaptive |
|---|---:|---:|---:|---:|---:|
| repeat 8 | 16792 | 1859 | 21174 | 1929 | 1987 |
| flip every 257 | 16944 | 3068 | 21301 | 4161 | 3203 |
| fair | 24789 | 24791 | 24786 | 24784 | 24781 |
| XOR mixture | 24581 | 24786 | 21164 | 1922 | 2108 |
| switch 8 to 13 | 20176 | 13376 | 11601 | 2106 | 2347 |

Against 24,576 literal bits add 9,520 bits once per row for actual decoder source including lag bank, update and parameters. Assume Python, known lengths and bit framing shared. One 8,192-bit message alone cannot repay it. Adaptive mixture totals 11,628. Switched adaptive totals 11,867. The switch block costs 129 each, next block 9 each. No evidence that the surprise itself saves bits. As in [hive compression](1225-hive-compression.md), changing which history is addressed matters. A fair stream and its partner masked by an eight-tick motif need 24,781 and 24,791 adaptive bits separately. XOR relation takes 1,987 versus 24,790 with an independent partner. Pay another 24,576 literal bits for the reference to recover both, plus the shared XOR convention. Complement both and the relation stays fixed. The later question “both high at 317?” is recoverable as false in all three because they differ. At tick 1 in seed 143 they agree and complementing flips the answer.

Attention proxy, no controller. Paired first halves cost 4120,4128,4125 bits excluding headers. Continuing fair second halves cost 4128 each. New repeating structure costs 346,396,392. Rank by improvement and the repeating stream wins 3/3. Rank by persistent cost and noise wins. This comparison mixes environmental change with adaptation. Fixed dual already beats selection on switches. No case yet for growing or persisting new volumes. Next question is whether an unlisted lag can earn its description on later blocks after paying for the search and retaining the level cue.

### Decision

Manager also coordinated. Two fresh blind advisers covered dynamics/signal processing and information theory/neuroscience. Project reader had context. Their objections added cut and timing, coverage and exact reconstruction checks. Treasurer funded a small CPU replay, then the blank twin and one spatial bridge. About seven minutes elapsed including review, three advisers and Treasurer, no reliable per-agent token or CPU meter. Batch loop-sieve-project unmatched, zero credit. Outstanding cached, uncached and output costs 2,614,784 / 38,057 / 12,612 tokens, none cleared. Stop here. The cheap blank and direct-level checks changed the interpretation more than extending the lag bank would have. No deployment, biological claim, feedback learning or growth test.
