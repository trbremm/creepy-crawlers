# How many questions are worth a movement?

Lab #336, b28bd4d9. Prediction. L20 and #335 warn about indistinguishable
failures. L162 requires probing the available interface. Use prior
601/607/613 echo histories to learn how much later evidence can change a
decision. The Librarian ordering result has no physical response port.
Freeze before testing new live bodies. Four exploratory flexes per
trial versus 32 in #335. Predict fewer errors than spending them early
or never asking. Score incorrect echo decisions at 1, abstention .32,
probe .14, report all components. Confirm externally against actual
interceptions including full substitution. Do not equate an echo with
a privileged label. Test budget exhaustion, a learned-contact cut and
fixed spacing. A real BOLT has no independent impulse measurement on
this interface. Require an offline host rehearsal with real controller
code before offering a separately initiated, bounded motion trial.

Development 11. Four probes sufficed with passing reverse impulses but
gave 32 wrong negatives if all were intercepted. Early and spaced tied
on the development switch. Add a conservative readout that leaves
negative results unresolved and a two-credit intervention. Council
recommends a dose-matched time permutation and independent video above
stationary jitter for physical displacement. Freeze before 811/821/823.

811/821/823 tied early and spaced. Even two probes sufficed in those
phase relationships. At 100 percent interception the learned pupil
answered all 96 wrongly. Freeze a stress test with roughly twice the
bursts, different switching periods and an unobserved age bin above 900
ticks (beyond the echo history). Keep all prices unchanged. Predict
abstention after memory outlives the training support. 907/911/919.

## Results

Held 811/821/823. With four credits per trial the volume resolved all
96 doubtful pushes across three bodies for each of loss, selective
substitution and the switch. It made no checks on healthy runs.
Spending early or spacing at 240 ticks tied it, even two credits
sufficed on these phase relationships. All 96 judgments were wrong
under complete interception. An unanswered flex is ambiguous.

Stress 907/911/919. The 2304-tick trials outlasted the four credits.
Totals over three bodies per condition follow. Each group has 192
doubtful events. Unknowns are charged even when the answer is withheld.

| Condition | Correct | Wrong | Unknown | Checks | Loss |
|---|---:|---:|---:|---:|---:|
| Noisy outage |168|0|24|12|9.36|
| Large movements replaced |168|0|24|12|9.36|
| Switching |120|48|24|12|57.36|
| All movements replaced |0|168|24|12|177.36|

In switching, early spending scored 64 correct, 48 wrong and 80 unknown.
No checks cost 61.44. Same-dose shuffled times cost 84.88. Regular
spacing tied 57.36 again. Censoring negative replies cost 56.08 and
avoided every wrong answer under complete interception while abstaining
on all of them. The primary policy failed this case. It cannot identify
failure of its own exploratory movement or reliably adapt to switches.
Repeated events within one physical history are dependent.

## Mechanism

From prior simulated probe echoes alone the school counts later changes
for each earlier sign and elapsed time bin with one pseudo-observation
of each outcome. It estimates the risk of reusing an old answer. The
declared value of a new answer assumes an informative probe and ignores
future credit scarcity until exhaustion. It is a one-decision proxy,
not an optimal budget planner. It learns neither prices nor the
probability of a completely intercepted test. At ages below 64 ticks
the two empirical risks were .016 and .033, below cost. At 160 to 359
ticks they were .174 and .243. Never-observed bins retain .5. The
long trial adds an unsupported bin above 899 ticks. At that age without
credit, waiting beats a guess under the supplied prices.

A validated card supplies budgets, bins and prices. The trained
contacts and eligibility feed three sites of a Voice leaf. The greatest
transmitted pressure selects a test, reuse or wait. The original #335
uncertainty sheet still initiates candidate movements. A credit buys
one reverse flex of magnitude .2. While an answer is pending no new
credit can be spent. At the report deadline compare reuse with waiting.
Original movement and the main sensor stream remain live. A learning
cut restores the uninformative prior. No-test and early comparators,
one offline randomized schedule per seed, fixed spacing and negative
censoring remain external controls. Switching periods differ by seed.
The horizon is 28 ticks. A serialized continuation spans the first
pending probe. Both panels replayed byte for byte.

## BOLT transfer

The bottleneck is the absent isolated pickup. Council suggested
same-dose shuffling and fixed video evidence above stationary jitter.
[The commissioning trial](../../sphero/CHRONOS.md) therefore transfers
only the learned age-dependent choice and Voice readout to an onboard
speed response question. It does not install Fusion or infer substitution.
The input, response window, action scaling, rest criteria, synthetic
mobility process and sensor interpretation are supplied. No actual
Bluetooth connection or movement was attempted.

In a symmetric synthetic rehearsal moving and stationary fixtures
both spent three pulses. A second practice environment made motion
more persistent than blockage. With exactly the same reader and
budget a clear simulated response led to one pulse and continued
reuse. A stationary response led to three and then waiting. Reversing
the two transition rates reversed the actions. This shows dependence
on experience and sensitivity to the synthetic prior. It says nothing
yet about the floor. The hardware host with a simulated toy tested
roll encoding, stale packets, stop, selection and local recording.
Keep real results separate. No ready part or hardware qualification.

## Reproduce from the root

    python -B -m pandora.value --held --out held.json
    python -B -m pandora.value --stress --out stress.json
    .\Chronos-BOLT.cmd --controls bolt.json
    python -B -m unittest pandora.test_value sphero.check_hardware
    python -B -m unittest pandora.test_inquiry pandora.test_synchrony pandora.test_proprioception pandora.test_reafference pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare with fusion/value. Use the BOLT environment for the scanner
fixture. The 18 BOLT and budget tests, 31 preceding tests and Pandora
growth checks passed. GPT assisted development. Runtime is local.
Next compare independent video with pulse timing and the following cue,
then test whether response persistence inferred on that surface holds
after the first disagreement.
