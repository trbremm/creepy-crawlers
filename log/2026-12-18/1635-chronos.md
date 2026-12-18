# Chronos — can a volume find its own arrivals?

Lab #326, starting at ab24e4ba. Prediction before the run. The blind
oscillator adviser favors a change in direction over a repeat during
ringing. The developmental reader favors longer causal history. Cajal
asks for a gain schedule from another sequence. Test all three. L29
suggests fixed latency, L100 an external tolerance and L193 counting
echoes. Reuse Fusion 2's ring, the causal readout idea from 1938bf04
and temporal forecasting from 119b3968. The 8771b957 repeat gate
receives discrete symbols so it cannot supply the initial segmentation.

On identical distal traces compare ordinary reception, multiple time
scales, predicted residual, both and adaptive excitability. Practice
is a single unmarked stream of sparse contacts. No label, count, event
time, stimulus site, boundary or expected answer enters the receiver.
Use sites 0 through 7 in fixed spatial correspondence, local shared
coefficients and an inherited landmark response. No global clock input.
An independent examiner charges all extra or missed events through the
tail and measures order and activity. Use one fixed delay per arm
calibrated on practice only, plus or minus two ticks. Keep raw emissions.

Development 11, 29, 47. Freeze before 101, 103 and 107. A full stream
requires every event, correct order and zero extras. Require all matched
second-contact challenges, silence, regular and irregular streams, weak
inputs, preserved memory and identical restart for promotion. Reject a
specific benefit of adaptation if a fixed or replayed gain ties it.
Do not double Fusion on a partial result. Budget one five-arm panel,
diagnostic controls and one development revision. No hardware.

Owner refinement before the first run. A fast reflex records all samples.
L98 and the 1108 seam rhythm failure suggest testing the relative phases
of three damped oscillators per receptor. Predict fewer echoes when
relative phase agrees with practice. Compare the same reflex alone,
independent phase shifts preserving energy, and a common phase rotation.
If a shifted or fixed gain gives equal timing, do not credit synchrony.

Development 11. Prediction with multiple rates found 143/152 and five
extras. Adaptive gain tied a constant gain at 143 and three extras.
Multiplying by synchrony yielded 140 with two extras. The fixed phase
offset gave 31 with one extra. Development revision before held runs.
Freeze strong candidates above .55, let weaker peaks above .35 through
when alignment exceeds .9. Compare rejecting or admitting all weak
candidates, rotating relative phases and shuffling admissions within
receptor and .1 drive bins. Require more hits than shuffle at equal
count and fewer extras than admit-all. Score rare repeats and the last
remembered location separately. No further tuning on reserved streams.

## What the receiver got

Mendel validates a 700-site Fusion ring and the receiver recipe. Separate
restricted Node processes simulate the mesh and run the receiver on the
same eight distal samples per tick. No feedback to the source. This is
causal sensing on fixed synthetic sequences, with a supplied readout
architecture. It is not a closed-loop body or autonomous development.

All arms register raw frames reflexively. We supply a trough below -4.4
followed by a rise as a local teaching signal, shared ridge fitting and
peak normalization on practice (16 landmarks). Multiple rates add a
16-frame history and pools at 1, 1/4 and 1/16. Prediction uses eight
past frames and neighbours. The reader confirms a peak one tick later.
Last location comes from decaying traces. The examiner alone fits the
practice lag (64 for the combined arm). Adaptive gain uses local activity
pressure. The .975 damping supplies a subcritical starting point. We did
not establish criticality. Reversed gain replay and constant mean gain
are retrospective controls. Wave periods 6, 12 and 24, retention .8,
.9 and .95 and lateral mixing .06 are supplied. Practice sets the phase
reference. Relative phase can scale drive or admit a weak local peak.

## Held results

456 contacts in 24 streams. Cut probes excluded and retained in records.

| Receiver | Hits | Extras | Order errors | Exact streams |
|---|---:|---:|---:|---:|
| Ordinary |416|428|8|9|
| Multiple rates |429|46|2|18|
| Forecast residual |409|2047|8|3|
| Both |429|26|4|18|
| Adaptive |422|14|3|18|
| Phase gain |421|18|5|18|
| Reflex plus phase rescue |437|97|4|15|
| Admit all weak |447|200|4|15|

Both passed silence, regular, omission, repeat, delayed and opposite.
Irregular had 89/96 with 16 extras and weak had 76/96 with ten.
Scrambling history yielded 421 hits and 1038 extras. Constant gain
gave 427 and 20, reversed replay 428 and 21. No decisive adaptive win.
Common rotation preserved phase gain emissions exactly. Relative offsets
gave 106 hits and three extras. Phase matters to this circuit, but
matched shuffles of weak admissions gave 436.9375 mean hits against 437
(32 shuffles, only 84 movable candidates). No selective rescue shown.

Last location including silence passed 21/24 for both, 22/24 for rescue.
Both versus ordinary averaged 30.17 versus 41.22 activity units per hit
and 20282 versus 820 learned read products per hit. Maximum serialized
state was 10690 versus 4685 bytes. Squared drive and trace activity and
partial operation counts cannot establish physical energy efficiency.

## Fusion 2 replay and failure

Older checkpoints were already moving. Starting both with empty history
passed 0/852 pairs. Adding 72 preceding frames gave 828/852 within two
ticks and 756 strictly, but emitted 77 prefix signals per checkpoint.
Rebuilding from the four-way join reproduced physical state and the
same pair scores. Each reconstruction had 101 extra emissions before
the first impact, then all 66 training contacts with no further extras.
The single remaining lead-in event at +4 fits the final training impact
60 ticks earlier. History relocates the failure to attachment. At gap one
56/64 pairs per seed passed with tolerance. Same-site adjacent peaks
are impossible for this rule. Other gaps passed under tolerance.
Discarded an early replay that shared mutable receiver state across
clips. Each now resumes from a private copy, covered by regression.

No promotion. Next grow reception before joining, compare silent joins
with immediate taps without a mute interval, then test adjacent repeats.
Keep sudden changes in the tissue itself distinct from outside contacts.

## Reproduce from repository root in PowerShell

    python -B -m unittest pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds
    python -B -m pandora verify fusion/chronos
    $run = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
    python -B -m pandora.fusion_challenge "$run/check" "$run/checkpoints"
    python -B -m pandora.chronos_pairs "$run/checkpoints" "$run/pairs.json"
    python -B -m pandora.chronos_pairs "$run/checkpoints" "$run/warm.json" --warm
    python -B -m pandora.chronos_history "$run/checkpoints" "$run/onset.json"

Compare the three extra reports separately against fusion/chronos.
13 unit tests passed and the six-seed panel replay matched. The task
force supplied independent oscillator advice, stream design and matching.
One GPT-assisted Oppenheimer experiment completed locally. Zero unassisted
passes, eleven seats without separate assignments, turn count unknown,
no matched trend. The experiment passed its reporting gate. The receiver
failed the promotion gate.
