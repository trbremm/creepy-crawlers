# When memory warms the body

[Prediction](../log/2026-12-16/2001-can-costly-memories-survive-a-quiet-phase-in.md) · [Audit](audit.json) · [Paired comparisons](controls.json) · [Contact histories](selection.json) · [Training](result/training.json.gz) · [Five forks](result/forks.json.gz) · [Pool lead](../debt/pool/2026-12-16-costly-contacts-preferentially-retain.md)

**Exploratory lead.** Frankenbolt learned to preserve predictable contacts more strongly. Quiet pruning and replay together reduced later strain most on average. Passive rest gave better predictions of old pushes. These two outcomes can diverge.

## Try it in one life

Run `python -B -m pandora.sleep_play`. Enter `4101 all 32` to fork one adult five ways. Try `4101 both 8` or change the seed through 4132. Each line restores the same trained volume, location, load, heat and noise. The first three errors measure prediction before feedback. The last number measures mean strain over 32 further waking steps. In 4101 rest beat the combination (.259 vs .304). Changing duration changes the weather encountered on waking too.

## First study · Is the expense selective?

The [continuous ring](../frankenbolt-incidental/README.md) still gives eight places, two possible moves and a push of length .42. At each place one exit always gives the same push. The other gives an independent direction on each step. After 80 moves the surroundings change for another 80. The body and memory continue without a reset. All four policies face the same 32 seeded environments, weather and noise clocks. Paths can diverge.

| Policy | Mean heat | Mean strain | Old error | Recent error |
|---|---:|---:|---:|---:|
| Adaptive, heat disconnected | 0 | .101 | .0315 | .0401 |
| Paid, slow uniform decay | .852 | .513 | .0410 | .0539 |
| Paid, average the local decay rates | .574 | .392 | .0859 | .0501 |
| Paid, local adaptive decay | .638 | .330 | .0431 | .0366 |

Adaptive decay reduced strain in 20/32 lives against each paid control. It spent more than the averaged-rate control. This comparison does not fix a common energy budget. The free arm uses the same adaptation law with no heat. The pressure of cost did not create the mechanism by itself.

[Local mechanism](../volumes/sleep.py) · A new texture and motor combination can grow an address from the inherited 1,024-feature oriented contact key. Similar keys can share one. Each address has two 48-site fields, a working prediction and a slower trace. Local credit tracks how much squared sensory error the working field saved against predicting zero. Good predictions protect a trace from decay. Heat accelerates loss of unprotected traces. The running estimate and the deformations are learned. The rule that predictive savings deserve protection is supplied. No world labels, assessment results or lists of reliable exits enter the brain.

A [matched exposure check](selection.py) froze the same adult and heat and measured one maintenance step. After one experience, both kinds of contact had zero credit. After exactly four experiences, repeatable contacts retained 96.72% of their amplitude versus 94.20% for unpredictable ones. Averaging the rate left both near 95.4%. This is a fixed-state intervention, with 78 repeatable and 68 unpredictable contacts in the four-experience group.

[Physical cost](../pandora/sleep.py) · Every tick the body pays .15 per address plus the total absolute field amplitude divided by 48. Heat retains 90% of its previous value and adds .01 times that upkeep. The strain buffer shrinks from 2.4 to 2.4/(1 + heat). The fixed term includes address and credit upkeep. Units are simulated. No separate energy charge for computation or replay was modeled.

## Second study · What did sleep preserve?

Each of 32 paid adaptive adults starts all five conditions, each lasting 32 ticks. The four quiet copies have no movement or external feedback. Load still dissipates, contacts still cost heat, and the noise clock advances. The waking copy keeps moving and learning. The comparison with rest isolates quiet operations better than the comparison with waking.

| Condition | Contacts | Upkeep after interval | Old error | Recent error | Novel error | Later strain |
|---|---:|---:|---:|---:|---:|---:|
| Continue waking | 31.34 | 9.507 | .0490 | .0318 | .0897 | .336 |
| Passive rest | 31.06 | 7.525 | .0480 | .0340 | .0891 | .265 |
| Replay | 31.06 | 7.393 | .0503 | .0369 | .0889 | .231 |
| Prune and recalibrate | 23.59 | 6.364 | .0506 | .0362 | .0890 | .226 |
| Replay, prune and recalibrate | 23.59 | 6.224 | .0535 | .0394 | .0888 | .213 |

Each frozen probe measures mean squared vector error across all 16 possible contacts in the old, recent or unseen surroundings. The target is the fixed push or zero, the mean of the random pushes. The novel errors cluster near the zero-prediction reference of .0882. Later strain comes from 32 additional live moves in the recent surroundings. The combined condition beat passive rest on strain in 25/32 worlds. Replay alone beat rest in 29/32 but its median improvement was only .0021. A few trajectories have large effects.

Replay internally circulates one surviving address per tick, reconstructs the working prediction and nudges the contact field toward its slower face. No training path is played into the brain. Pruning removes the bottom quarter by mean learned credit, rounded down, once at the start. Recalibration rescales each receptor to approximate its former root mean square activity within bounds. The combined condition prunes first. Replays use the remaining addresses.

**What actually disappeared?** The 32 adults had 994 address rows. The pruning intervention physically deleted 239 rows and their associated fields. Of 495 exclusively unpredictable rows, 237 were deleted. Of 493 exclusively stable rows, none were deleted. Two of six mixed rows were deleted. Lost probe matches numbered 243, including three fixed matches, because different inputs can share an address. The two pruning conditions start from the same copies, so these counts are reported once.

An [isolated check](controls.py) shuffled the learned credits before cutting the same number of rows, eight times per adult. Immediately after pruning with recalibration, old and recent errors were .0457 and .0302 with learned selection versus .0550 and .0487 with shuffled selection. These measurements precede the rest of the sleep interval.

## Scope and replay

[Mendel](../mendel/sleep.py) checks a closed extension of the Horizon contact recipe. The volume owns predictions, selection, motor requests, credit, replay and structural change. Pandora schedules sleep and supplies the environment and measurements. We supplied the length, cut fraction, replay order and recalibration law. There is no autonomous decision to sleep. This is a single-density simulated body. An unpredictable contact could be important in a different world. Next try a rare push that matters for safety or recovery.

~~~powershell
python -B -m pandora grow "Let's try it. Give remembering a physical cost and see if Frankenbolt can learn what to remember and what to forget. Then run the five-way sleep experiment." --body Frankenbolt --test sleep --out sleep-fresh
python -B -m pandora verify frankenbolt-sleep/result
python -B frankenbolt-sleep/audit.py
python -B frankenbolt-sleep/selection.py
python -B frankenbolt-sleep/controls.py
~~~

The hive-disconnected full replay matched. All 128 midpoint training restarts reproduced their tails. All 160 forks restored the same pre-interval probes as their respective adult. The 32 adult checkpoints are in [result](result/).
