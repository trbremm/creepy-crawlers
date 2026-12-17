# Can we predict the next sensitive moment?

Starting at 340fc777, follow the reply from either neighbour that changed the jet at tick 95 of the touched recording. Lookup for phase perturbation suggested L231 (vary phase, split readout from field) and L193 (watch strength as well as rate). Reuse touch-donors and the lateral probe's receiver substitution.

Prediction before the scan. The receiver adds both sides. A one-tick deficit of 1 in the sum at cell 28, delivered on the left, right, split or as a local -.09 current, should give identical jet traces within 1e-8. This is a wiring check. The harder prediction is that sensitivity recurs four ticks before the jet crosses .5 upwards, as at 95 before 99. Test the next five cycles at that offset against the preceding and following tick and a half-cycle control. Compare the next 100 samples' RMS jet difference from the corresponding original. I expect the median at -4 to exceed all three. Check the same rule on the second donor B and a fresh simulated starting layout on fixed inputs. A failure would argue against a transferable clock. All tests are in the isolated brain.

The first scan shows high sensitivity only in touched A. Prediction before the crossover. At tick 95 it should follow the brain state immediately before the perturbation rather than the rest of the input recording. Swap the three delayed rows and the running expectations independently. Compare each branch with the exact same hybrid without the current decrement.

## The same sum produces the same trace

Run `node kraken/phase-window.mjs` from root on Node 22. [Script](../../kraken/phase-window.mjs), [results](../../kraken/results/phase-window.json), [previous test](0431-kraken-lateral.md). Compare the [selected 20 ms touch](0323-kraken-touch.md) on A, donor B with its motion and effort samples, and a fresh 16 s unassisted swim from the same birth with food coordinates transformed by (x,y) to (.98x-.2y,.2x+.98y). Its isolated sensory replay reproduced all 400 original jet samples to 1e-10. No body responds to the interventions.

Subtracting one unit from either returning channel, half from each, or .09 directly before the receiving cell's tanh at tick 95 gave exactly the same jet trajectory here. Its 1.875 Hz amplitude fell from .35436 to .19118. Removing .80 of this local dose left .35434 and .85 left .19228. This confirms the sum in the code and the sensitivity of that state. It does not show that neighbouring lobes can freely trade jobs.

## The clock prediction failed to travel

For each recording, compare an isolated one-tick -.09 input to lobe 5 cell 28 against the unchanged continuation. Report root mean square jet command difference over 100 ticks including the intervention. Use the first five upward half-power crossings after index 99. Index 0 is 8 s. The offset -17 is approximately half a cycle before -4.

| Median difference | -5 | -4 | -3 | -17 |
|---|---:|---:|---:|---:|
| A with extra touch | .001200 | .001832 | .000739 | .000007 |
| B | .000103 | .0000025 | .00000034 | .0000024 |
| Fresh food layout | .001168 | .001072 | .000175 | .000004 |

The prediction ranked first only on A, and the later median was tiny beside .10445 at tick 95. Scanning 241 ticks per record gave maxima .10727, .00223 and .00272 respectively. A strong beat can coexist with very low sensitivity. These are three correlated records from one genome.

## What had to agree at tick 95?

Each row measures the difference between perturbed and unperturbed continuations of the same hybrid. H is the three rows of delayed activity. E is the set of learned running expectations in all lobes. F is the sensory input from the intervention tick onward, including that tick. Only one component changes per row from the first.

| H | E | F | Jet difference |
|---|---|---|---:|
| A | A | A | .10445 |
| A | A | B | .00545 |
| A | B | A | .00317 |
| B | A | A | below .00001 |

A denotes A with the added touch. The state alone did not carry the sensitivity. Replacing just the continuing touch at arm 5 segment 3 with B's steady contact reduced .10445 to .00578. Replacing every other touch while retaining that one left .10410. At tick 68 the corresponding values were .10723, .00165 and .10713. Pressure, vision or depletion swaps alone left both differences above .104. These follow-ups reuse the selected recordings and do not establish a general requirement.

Next test whether the same contact arriving **after** the perturbation can erase its consequences. Delay the start of the substitute contact while measuring differences before and after the switch. Try a brief return to contact and compare against steady contact. Distinguish the event of contact from how long it lasts.
