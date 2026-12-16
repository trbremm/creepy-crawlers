# Can yesterday's write change tomorrow's window?

[Prediction](../log/2026-12-16/1818-aster-timing.md) · [Genome](genome.json) · [Volume](../volumes/aster_timing.mjs) · [Twin](../pandora/aster_timing.mjs) · [Results](results.json) · [Paired lives](trials.json)

**Exploratory twin result.** Aster changed his memory timing. Even writing at the same total strength usually predicted better. Keep the steady control.

## Watch one write

In [life 501](life501.json) at tick 120 (12 s), the glands alone would give the new write receptor a multiplier of 0.623. Its accumulated delay shifted the phase by 2.523 radians, giving 0.802. At tick 121 the actual mean squared projection error was 0.000186. Restoring the previous experienced face while retaining all other state gives 0.000243. The resulting positive credit of 0.129 can first change the window at tick 122. At tick 217 the learned gate increased the multiplier from 1.044 to 1.711 even though a standard write harmed the next forecast.

## Mechanism

[Mendel](../mendel/aster_timing.py) validates a closed extension of the two-cap Aster genome. [Pandora](../pandora/aster_timing.py) runs the existing rings and living volume with the hive disconnected. Only the write receptor of the oriented memory receives a deformable phase lag. The original gland phases still drive pressure and recall. The original gland module now exports its cap constructor. Its earlier source receipt was updated after checking that removing the export exactly restored its previous fingerprint.

The multiplier is 1 + 0.95 cos(phase difference + learned delay). Every connected experience still writes something. The delay is a projection of seven plastic weights onto normalized local context (constant, two relative direction harmonics at the fundamental, surprise, strain, familiarity and original phase cosine). Aster already made the forecast before observing surprise. Each write leaves its phase derivative times context as an eligibility trace. On the next sensation Aster compares projection errors with and without that write using the same read gains. The difference divided by summed squared errors plus a small floor adjusts the tagged weights at rate 0.42. We designed the feedback, context and oscillator. No ticks, headings or useful-event labels are supplied. The shadow lasts one observation. It estimates the direct forecast effect conditional on identical sensations and other state.

## Six siblings in each of 16 fresh 24-second shoeboxes

Seeds 501–516. On the final 120 ticks independently replay the experienced face starting from its actual midpoint. Hold targets, keys and read gains fixed. The reconstruction checks each actual squared error to 1e-10. Rotate the 120 gains by 1, 7, 23, 60, 97, 113 and 119 ticks and average those seven RMSEs. Equal exposure means equal summed multipliers, not equal amounts of resulting deformation. The original phase column disables the learned delay on the same recorded inputs.

| Timing during second half | Own RMSE | Even exposure | Shifted | Original phase |
|---|---:|---:|---:|---:|
| Continuing to adapt | .092089 | .090454 | .093508 | .092120 |
| Weights frozen at 12 s | .089245 | .088353 | .090587 | .090341 |

Adaptive timing won 4/16 against even, 13/16 against shifted and 10/16 against original phase. Frozen timing won 6, 13 and 11 respectively. Compare within each row. The two siblings can encounter different sensations after 12 s. In free movement the adaptive longest stall averaged 1.031 s versus .894 with learning disconnected, 1.269 reversed, 1.050 steady and .956 for the prior gland design. No reliable advantage established.

## Did Aster favour useful experiences?

The [follow-up](selectivity.py) tests a unit write against omission at each tick 120–238 using the same pre-write memory and next sensation. [Raw probes](selectivity.json) store the squared error reduction and the two gate settings. Ignore absolute differences below 1e-12. Average the opening for beneficial minus harmful unit writes within each life. The mean gap went from −.031 to +.023, improved in 11/16 worlds and was positive in 8/16. These 1,904 probes overlap. They do not represent independent worlds. Next test whether a trace lasting until a similar sensation recurs can outperform the one-step trace at equal exposure.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-aster-timing
python -m frankenbolt-aster-timing.selectivity
python -m unittest pandora.test_aster_timing pandora.test_aster_glands pandora.test_aster
~~~

For a fresh folder use the exact [request](request.json) with python -m pandora grow and options --body Frankenbolt --test aster_timing --out fresh-timing. The main verifier includes a separate worker restart midway through life 501. The follow-up regenerates selectivity.json separately. No T1 deployment.
