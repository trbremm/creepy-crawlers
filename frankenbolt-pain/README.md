# Should this hurt interrupt a whole act?

[Prediction](PREDICTION.md) · [Initial results](release/results.json) · [Straight-track prediction](STRAIN.md) · [Strain only](load/strain/results.json) · [Neither warning harmful](load/sham/results.json) · [Audit](audit.json)

**Exploratory lead.** Frankenbolt learned to reopen a nine-tick commitment according to the consequences of earlier pressure signals. A simpler pressure trace also worked. The result concerns a synthetic cost in a simulated body. It says nothing about subjective suffering.

## Swap the two warnings

Run `python -B -m pandora.pain_play` from the project directory. Type `train`, then `test`. Swap the meanings with `swap` and try `b`, `a`, `b`, `a` followed by `test`. Testing freezes experience. Training and individual visits change it.

On seed 903, side −1, A was initially costly. Both tests of A led to an interruption and both B tests to continuation. Immediately after the exchange, B caused four ticks of strain and left .765 charge deficit. The next A prompted a needless interruption costing .09. On the next B Frankenbolt interrupted and finished at .675. On the next A he continued and finished at .585. These are visits 33–36 of [the first ring-first life](load/strain/lives.json.gz). These habits are fallible. In this same life at visit 64 he broke off both kinds in the final test.

## What reached the fast port?

The [previous strip](../frankenbolt-grain/README.md) could miss trouble between two listens. We replayed acquisition of a nine-tick prediction from a fresh field and checked each of ten crossings against the earlier trajectories. The existing prediction and motor sheets then stayed fixed. Only the new pressure memory developed.

Two pressure pads receive equal contact, a left and a right pulse in either order, then equal contact. The two signals share onset, endpoint, energy and peak. The [fast receptor](../volumes/pain.py) accumulates a fading spatial trace. When contact ends, two competing sheets in the [earlier clown chooser](../volumes/clown_depth.py) use learned relief and familiar load to decide whether to reopen the act. The open option costs .09 on both deficit channels and samples local polarity for a fresh motor request. Continuing holds the old motor. The new field sees only the pressure history, current bodily needs and actual deficit changes after its own decision. No hazard label or unchosen outcome enters the learner.

On a changed strip a harmful contact precedes reversed polarity. Remaining on the old motor adds .045 strain each tick and loses progress. In the separate straight-strip study the trajectory stays the same and interruption releases the load even when the new motor points the same way. The sham removes strain as well. This isolates what the new bodily cost contributed. Practice ends contact after five ticks. Probes end it after four or six with .95 or 1.05 pressure. The opportunity at release is designed. The choice at that opportunity is learned. This does not establish a learned interruption time, protection against unannounced hazards, live modification of the underlying abstraction or a physical T1 capability.

## What counted as a win?

Each reader used eight courses from the nine-step study and two opposite initial mappings. Four noise seeds recur across physical mirrors. Each of the 16 histories got 32 free visits, then 32 more with the meanings exchanged. Tests on both orders and two release times share those histories. Results below are paired final probes, not 64 independent animals. All readers used the same memory law. Lower final dominant deficit is better.

| Straight track, strain only | Interrupted when harmful / 32 | Interrupted when safe / 32 | Mean deficit |
|---|---:|---:|---:|
| Ring moves grid | 32 | 6 | .6384 |
| Grid moves ring | 32 | 0 | .6300 |
| Direct pressure trace | 28 | 0 | .6356 |
| Always reopen | 32 | 32 | .6750 |
| Always continue | 0 | 0 | .6750 |
| Ring first, transient trace cut | 12 | 12 | .6750 |
| Ring first, learned field cleared | 16 | 16 | .6750 |

Before learning, the ring-first reader interrupted 24 harmful and 24 safe probes. At visit 32 it interrupted 32 harmful and 12 safe. Following the swap it scored 32 and 6. With neither order harmful, interruptions fell from 48/64 to 8/64. A permanent commitment won that sham condition. In the initial changed-strip study the ring-first and plain versions both scored 32 and 0 after reversal. Grid first scored 28 and 8.

The mistakes during development matter. On the first newly harmful straight-track encounter only 6/16 ring-first lives interrupted. That rose to 16/16 by the third and fell to 10/16 on the sixteenth. The [audit](audit.json) tracks all encounters. Within each phase A in the audit means the currently loaded order and B its opposite. In the sham the same grouping is nominal only.

## Where the Resonant Volume research enters

The earlier grain circuit used Horizon's oriented plastic tissue, Fourier contacts and local competition. It had no ring-grid interaction. Here the [instrument's field equation](../resonant-volume/field.js) is evaluated at all 48 inherited sites at each pressure sample. Signed pad difference shifts phase. Ring-first and grid-first exchange which carrier displaces the other. The [numerical comparison](field_check.py) agreed with JavaScript to within 2 × 10⁻¹⁵ at the tested phases. The [atlas](../resonant-volume-handoff/ATLAS.md) motivated keeping the ending fixed and testing order. The direct baseline projects the same pads onto the site axes. All three use a .55 trace, twelve spatial readings and the same normalization.

The advantage changed with the fixture. The plain reader tied the best on the changed strip and avoided more needless stops than ring-first on the straight strip. This supports the value of temporal information. It does not show that resonance is necessary or demonstrate the [shared-medium hypothesis](../resonant-volume-handoff/AGENDA.md). The pressure-driven field has no independent oscillator or travelling wave.

## Replay

[Pandora](../pandora/pain.py) records the request, hosts the fixture and measures independent frozen forks. [Mendel](../mendel/oriented.py) validates the unchanged Horizon recipe. The pressure wiring, transduction and delay are an isolated experimental addition. No genome was promoted. All 144 life continuations matched after a new process loaded the fields and random streams at the swap. No hive imports or Python socket or subprocess attempts were detected inside the life workers. [Audit arithmetic](audit.py) reconstructs final deficits from delivered motors and checks fixed-action matches, pressure cuts and restoration.

~~~powershell
$goal = (Get-Content -Raw frankenbolt-pain/release/request.json | ConvertFrom-Json).request
python -B -m pandora grow "$goal" --body Frankenbolt --test pain --out warning-fresh
python -B -m pandora grow "$goal" --body Frankenbolt --test pain_load --out load-fresh
python -B -m pandora verify frankenbolt-pain/release
python -B -m pandora verify frankenbolt-pain/load
python -B frankenbolt-pain/field_check.py
python -B frankenbolt-pain/audit.py
~~~

[Independent verification lead](../debt/pool/2026-12-16-frankenbolt-learns-when-pressure-warrants.md). A useful next test would move the impulse into the middle of continuous pressure so that waiting for release sometimes comes too late.
