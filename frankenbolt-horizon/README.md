# Frankenbolt · Horizon

[Ten patterns in the same medium](SIMMER.md) · Silent returns, reversed orientation and delayed judgement.

[Recursive crossings](RECURSION.md) · What survived five rejected possibilities?

[Crossing two neighbourhoods](CROSSING.md) · A sixth candidate neither source can supply alone.

[Learned neighbourhoods](NEIGHBOURS.md) · Explorers grow and prune connections from descendant responses.

[Plastic explorers](PLASTIC-SEARCH.md) · Experience changes the geometry of the next search.

[Explorer and judge genomes](GUILDS.md) · Independent breeding, coevolution and crossed partners.

[Designer genomes](DESIGNERS.md) · Eight generations of inherited search strategies, with shuffled credit and uniform search controls.

[Growing the design process](DESIGN-SCHOOL.md) · A two-stage genome selection school learns which changes to keep.

[Combining two separate memories](COMPOSITION.md) · The same movement and drift combine well on ordinary ground. Limited traction breaks the prediction.

[Remembering an imagined movement](ORIENTATION.md) · Opposite faces preserve source orientation. Finer contacts improved exact recall and lost tolerance to incomplete cues.

A scaled design for the owner's paired lobes, common stem, extrapolator and plastic curved tree. The working hypothesis is that imagination is prediction running ahead of correction. The tree we draw might be the history of the paths that remain possible in a deforming medium.

**[First running Horizon experiment](PRESENT.md)** · Four temporal depths on the fractal twin. Swapping the two temporal sources left the entire comparison trace unchanged.

**Original scale proposal** · Design and numerical checks of the founder geometry. No scaled organism has been trained or run. [Design parameters](design.json) · [Measured geometry and sizing](audit.json) · [Reproduce the checks](check.py)

## An experiment you could recognise

Frankenbolt approaches a corner. Just before contact, interrupt his observations. In one history he was slipping, in another he was gripping. Arrange the last observation to be identical. Does the earlier difference survive long enough to make him anticipate different consequences of the same roll? Can an actual contact interrupt the wrong continuation? Can he avoid pressing into the wall next time without losing his ability to travel?

A ball that draws beautiful loops in silence has passed a dynamics test. This experiment requires the loops to carry specific, useful predictions.

## The anatomy

~~~text
 real acceleration, light, touch                   delivered motor copy
               │                                           │
      calibrated sensory boundary                          │
               ├─────────────→ first prediction error ←────┤
               ↓                          │                │
     integration and confidence           ↓                │
     ╭───────────────────┬───────────────────╮             │
     │ left lobe         │        right lobe │             │
     │ 16 neighbourhoods ⇄ 16 neighbourhoods │             │
     │     8 overlapping temporal bands      │             │
     │ elastic bend · plastic rest · polarity│             │
     ╰─────────┬─────────┴─────────┬─────────╯             │
               └────→ shared stem ←──── delayed prediction │
                         │                   ↑             │
                one motor intention   extrapolator ←───────┘
                         ↓                   │
               transport → body       predicted sensation
                                             ↓
                              recurrent sensory boundary
~~~

Keep the [original predictor](../frankenbolt-extrapolator/README.md) intact as the first working comparison. Grow each of its 32 lobe volumes into a family of overlapping time scales. Retain one common stem and one prediction field so cooperation and communication bottlenecks remain measurable. Each tile reuses 48 neural sites and associates one material site with each of 107 bonds. Neural sites and bond sites are different counts.

| Temporal bands | Tiles including stem and predictor | Neural sites | Material sites | Two history channels, MiB |
|---:|---:|---:|---:|---:|
| 1 | 34 | 1,632 | 3,638 | 7.80 |
| 2 | 66 | 3,168 | 7,062 | 15.14 |
| 4 | 130 | 6,240 | 13,910 | 29.82 |
| 8 | 258 | 12,384 | 27,606 | 59.18 |

This is eightfold growth of the lobes. The last column budgets only float32 load and shape histories at 281 samples per site. It excludes network weights, working state, imaginary copies, temporary arrays and training. The reference uses float64 for validation. Cache one sparse neighbourhood table per geometry. At maximum spread there are 225,492 unordered within-tile pairs. Do not materialise a dense space-time matrix. Batch sites by delay interval and benchmark ring-buffer reads before increasing size. Cost and real-time operation are unmeasured.

### Give time an anatomy

Each site is a compact region of influence in three spatial coordinates and positive elapsed time. The fourth coordinate measures **when an influence arrives**. Store time in seconds. Use a proposed 5 ms material step and retain the original 20 ms neural interface. On each size rung use geometrically spaced peak delays from 50 to 800 ms, with 50 ms alone for one band. At eight bands the peaks are 50, 74, 110, 164, 244, 362, 538 and 800 ms. These are starting delays, not prescribed oscillations. Initialize the stem and predictor on the shortest band. Keep a direct first-step motor path.

Inside a tile, for an emission from i at t and a receiver j at t+a, use

~~~text
D² = ||xᵢ − xⱼ||² / (rᵢ(t) + rⱼ(t+a))² + ((a − τᵢ(t))/wᵢ(t))²
K  = max(0, 1 − D²)²  for a > 0
~~~

Emission carries its own immutable signal and shape. Each radius starts at .18 and can reach .30. Initially τ = band peak × (1 + .25 stretch) and w = .4 τ. Thus earliest support is 30 ms, latest is 1.4 s. First couple radius and reach through one bounded local stretch, as in the [107-site cloud](../frankenbolt-cloud/README.md). Then separate their plastic rest values. Test whether one tissue needs long memory and short spatial range while another needs the reverse. Compare identical delay banks with fixed support. Duration, delay and phase are distinct quantities.

Between tiles retain the old longitudinal lobe joins. Add reciprocal contacts only between adjacent bands at homologous sites and between mirrored patches across lobes. Start with a normalized shared contact budget so adding bands cannot multiply total input power. Map sides by geometry and declared port normals. Reflect lateral input and output exactly once. Keep the two lobes' material state independent. A movement copy is common evidence, never a left or right instruction. Compare parallel, mirrored, crossed and disconnected joins, and swap the physical sides. Reversing arbitrary node IDs must preserve physical arrows. Audit a perfectly balanced birth and a small seeded imperfection separately.

### Four kinds of memory

| State | What changes it | How to detect it |
|---|---|---|
| Fast activity and elastic bend | Current load, incoming packets, damping and recovery | Release the signal and measure ring-down |
| Eligibility and local chemistry | Recent coactivity and delayed real prediction error | Shift a pulse in time with total dose held constant |
| Plastic rest, resistance and seam sign | Sustained strain exceeding local yield, modulated by verified consequences | Wash out activity, stimulate again, transplant signs or rest separately |
| Developmental structure | Repeated unresolved loss after local tuning has saturated | Add a neutral bud, remove it in a twin, and test the missing distinction on fresh histories |

Use [the shelf material](../hyper_shelf/README.md) for the elastic and yield control. Begin with its 80 ms recovery, .3 yield and .4 s plastic timescale as comparison parameters. Run the existing [effort](../frankenbolt-effort/README.md) feedback separately. Test a damped second-order flow state against the first-order material at matched gain. Storage, momentum, damping and stiffness are tunable physical analogues. An oscillator is not a requirement. A local stress envelope can suppress coupling at overloaded joins. Call this insulation only if a competing signal is attenuated while a useful message still crosses another path.

Give each lobe a finite activity budget. Replenish at the boundary, debit local squared activity, transmission and rest changes. Cap outgoing gain by remaining energy. Start with no growth. Never issue an action from a low-energy rule. Measure sustained activity per unit cost. Compare against simple damping at the same mean power.

## The central loop

At each real observation, score the **previous** forecast against the new observation before updating anything. The predictor receives calibrated acceleration, velocity inferred by the [existing integrator](../frankenbolt-inertial/README.md), and the command actually delivered. Save requested, permitted and delivered actions separately. Start in the twin with no coordinates, wall label, downhill label or directly sensed velocity. Compare with odometry as a separate reference. Real raw acceleration needs gravity compensation, a frame transform and bias estimation.

1. Propagate the last emitted packets through the current overlap. Read the sensory boundary at its actual timestamp. Track missing data explicitly. Absence of a reading cannot mean measured zero.
2. On measured channels compute innovation e = observation − prior forecast. Form the next boundary activity from prediction plus reliability-weighted innovation. Give the tissue both the signed error and its provenance. Suppress the innovation on missing channels.
3. Update local prediction contacts with the previous eligibility trace and verified error, initially using the [projected delta rule](../volumes/extrapolator.mjs). An imagined sample cannot teach itself that it was correct. It may change fast state and expend energy. Only a later matched real consequence can consolidate its trace.
4. Let the lobes drive the stem and predict the next consequence. During a real interval only the live stem owns the actuator. In a private continuation the motor copy loops internally and has no transport port. Measured evidence has priority when it returns.
5. Keep two baselines. The current [25-step private rollout](../frankenbolt-imagination/README.md) supplies a forced horizon, and the [127-fork tree](../frankenbolt-tree/README.md) supplies known addresses. In the experimental arm remove both scaffolds. The same medium continues under decreasing external coupling. Stop measuring when the energy budget expires, the signal loses predictive skill, or real input returns. Log all three times.

**The distinction that matters** · Predicting more steps in the same wall-clock second needs an internal integration rate separate from incoming data and a forecast timestamp for each result. A delay line alone cannot predict. Never compare a simulated future against an earlier observation. An old guess is corrected only by the observation at its own horizon and under the matching action history. An unexecuted alternative has no physical target.

## How a tree could appear

Start with no branch labels. Track packets by source, time and sign in an observer that has no influence on the tissue. A candidate fork occurs when two separated regions continue one precursor and predict measurably different consequences. A split in a drawing is insufficient. Suppress each region in a separate replay, restore it, then exchange its address while preserving energy. Ask whether the corresponding forecast disappears selectively and whether the other survives. Allow merges and loops. If the causal graph keeps merging it may be a graph rather than a tree.

Do not count different random seeds, three manually supplied choices, or separate simulations as simultaneous alternatives. Require a single checkpoint to contain recoverable conditional predictions for at least two actions before either outcome is revealed. Train any diagnostic decoder on separate lives. The stem must eventually use those distinctions through its own connections. Compare with a cheap two-output predictor, a fixed tree, a plastic tree and independent private copies at equal compute.

## Mathematical instruments

| Instrument | Job in this design | Test that can retire it |
|---|---|---|
| Complex plane and moiré | Compare nearby phase fields from sensory and predictive activity. Retain the complex cross-term z₁ conjugate(z₂), amplitude and order. Feed a bounded, delayed copy of the relative phase field back as a third grid in one arm. Let a circular and a Cartesian sheet intersect under the same rule. | Remove either carrier, hold energy and scramble relative phase, detune, shift both, reverse the order. Compare a linear error channel and clipping. A beat shared by unrelated sources proves nothing. |
| Fourier analysis | Analyse causal windows of activity, forecast and innovation at multiple durations. Use real timestamps, detrend, test window leakage, repeat at finer steps. Compute phase lag, cross spectra and power separately. | Match power with randomized phases. Cut the link while replaying the common drive. Verify that phase delay changes with source position and separation. |
| Graph eigenmodes | Project deformation onto the founder graph Laplacian. Track deformation of subspaces on the changing graph with sign and degenerate-subspace alignment. Keep the constant mode separate. | Compare random orthogonal coordinates and an equal-rank local readout. A mode matters if a selective intervention changes an unseen prediction. |
| Harmonics | Test whether a second harmonic recovers pairs merged by the first. Compare learned bands, jittered banks, integer ratios and incommensurate delays under equal bandwidth and energy. | Test new phases, translations, missing fundamentals, noise and opposed aliases. A higher harmonic may destroy a distinction as well as recover one. |
| Finite zeta weights | Allocate a fixed coupling budget across ranked bands using wₖ = k⁻ˢ / Σⱼ j⁻ˢ. Sweep s = 0, .5, 1, 2 with matched geometric, shuffled and learned weights. Use complex return phases only as an offline diagnostic. | Score absolute gain and late returns. First-arrival ratios can cancel the normalizer. Earlier [depth forecasts](../log/2026-12-12/1955-relay-depth-similarity-and-finite-zeta-weights.md) missed, and [zeta placement](../log/2026-12-11/1055-zeta-placements-tie-shuffled-sockets-and.md) tied shifted sockets. No special status for zeros or primes. |
| Topology and information | Measure what a receiver can distinguish about earlier events given the present input. Probe loop parity, mirror signs, address permutations, cuts and restoration. Estimate conditional information on held-out lives with shuffled labels and a declared precision. | If states merged by a proposed abstraction require different next actions, the map lost a distinction. If an inaccessible state remains decodable only by the observer, the creature has not used it. |
| Criticality | Perturb one local bend by ±10⁻⁶, track finite-time growth, recovery, saturation, participation and forecast error while varying recurrence in both directions. | Check size, timestep, fixed damping and gain. Sensitive chaos with worsening predictions fails. Reserve the word criticality for evidence beyond a single threshold. |

The only added live signal proposed in the first spectral experiment is the local cross-term. Global FFTs, eigenanalysis, information estimates and parameter sweeps stay outside the brain. A relative-phase signal is not automatically prediction error. Two fields can agree in phase while disagreeing badly in amplitude.

## First discovery to seek

**Can one predicted event open the route required for its own correction?**

The [geometry audit](audit.json) found three connected components of 43, 32 and 32 sites at minimum spatial support. At uniform stretch .25 the largest group contains 75. At .5 all 107 connect, but excluding edges with less than 1% peak weight leaves 75 and 32. At .75 the full graph survives that cut. One saved [cloud checkpoint](../frankenbolt-cloud/checkpoint.json) gave 75 and 32 even after the cut. This is potential peak spatial connectivity in the delayed material layer alone. Time windows, actual packet amplitudes, neural connections and other routes can change effective transmission.

Choose a source and receiver across the first near-contact before looking at outcomes. Teach the predictor from real twin encounters. Match two histories at the same final sensor frame and action. Give one a valid precursor and the other an energy-matched scrambled precursor. During a sensory gap, log whether a forecast deforms that interface before the correction arrives. Put an identical delayed probe at the boundary in both. Measure transmitted sign, arrival time, next forecast and the stem response.

Cut just that new connection while leaving stretch and load intact. Restore it. Then hold the channel open at equal average transmission. Remove prediction while preserving total input energy. Repeat with no plastic writes, with reversed time order, and with a matched ordinary delay line. Block or quantify bypass routes. A result counts only if the predictive opening helps the subsequent correction on unseen episodes and the effect vanishes selectively with the cut. An opening that admits everything is a gain change.

The [FFT check](check.py) also exposed a trap. Sampling 16 and 17 spatial cycles on a ring of 16 sites reports bins 0 and 1 while the relative beat still appears at 1. The beat can look right while both carriers are wrong. Use at least 64 angular samples for this probe and repeat at 128. Never use the 16 tile indices as a spatial Fourier grid.

## Acceptance and development

1. **Reproduce the parent.** Run the original one-step and half-second controls, the old receiver tests, and exact disconnect and restart checks. Compare with the [material shelf](../hyper_shelf/README.md). Its 333 adapters are experimental and most of the measured wave shift already occurs with elasticity.
2. **Isolate one bridge.** Use one tile and the test above. If it fails, locate the first failure among deformation, effective delivery, readout and action. Keep the cheaper passing supplier for each port.
3. **Run two lobes at one and two bands.** Test matched endings, swapped cue order, half-beat impossible twins, noise and module transplants. Measure preference both as a direction and as an axis. Use physical node relabelling controls, paired sensor reflections, exact symmetric ties and opposite acquired histories.
4. **Scale only on evidence.** Compare 1, 2, 4 and 8 bands with matched total energy, comparable parameter and compute controls, and a larger flat model. Test 5, 2.5 and 1.25 ms material steps with identical observations. Hold neural and observation rates fixed. Check a separately varied neural rate. Report performance per unit cost. The previous strong cloud's heading dispersion changed from .223 to .738 with step size.
5. **Prediction beyond stimulation.** For each arm use 12 development lives and 24 untouched paired evaluation lives across new surfaces. Vary motion lag, hidden drift, sensor bias, traction and contact. Score at 20, 100, 250 and 500 ms, then 1 and 2 s. Interpolate targets only in the evaluator. Split contact and free motion. Compare zero, repetition, shuffled history, a linear motor-history model, action-only updates, recurrence, and a no-learning twin. Score prediction before learning. Use independent lives as bootstrap units. Report all failures.
6. **Practical gate.** First win proposed at 500 ms: at least 10% lower free-motion acceleration RMSE than the strongest matched baseline, paired 95% interval excluding zero benefit, with no more than 5% worse contact error. Also require faster recovery to normal one-step error after observations return, and stable ranking across step sizes. These thresholds are design choices. The existing overall recursive result of .05169 versus .05298 m/s² would not meet a 10% overall gate. For behaviour require less sustained unproductive effort with travel and directional coverage preserved. Keep the actuator cut during imaginative probes.
7. **Development and inheritance.** Only after useful retention is established, let persistent local saturation compete for neutral buds using [the previous growth law](../frankenbolt-development/README.md). Compare equal-cost random budding and no growth. Test the strand alone, inherited deformation alone, both and neither. Useful inheritance is open. Do not silently enlarge a learner when the actual failure is an unreadable address.

### Ownership and handoff

Pandora keeps the want, the original question, the missing distinction and acceptance evidence. The hive may translate and build tools offline. Mendel validates developmental parameters. The live volume owns perception, the first action, prediction, surprise, motivation, rest changes and motor intent. No outside ranking of futures. A cost of persistent error or unresolved effort can enter as local strain in a later arm. To claim motivation, require the living stem to change its own response before a consequence, improve that consequence, and lose the benefit when the predictive return is cut.

Missing suppliers are the multiband Mendel dialect, a common clock contract between the two founders, an energy-accounted sparse runner, a conditional readout test for simultaneous futures, and the blind bridge school. The draft JSON is deliberately not a runnable genome. First deliver the bridge assay, its frozen parent, a negative control and a restart trace before wiring a scaled runtime. Snapshot site IDs, signs, all clocks, pending packets and their emitted shapes, weights, energy, eligibility, branch provenance, random state and the last delivered action. Repeat with the hive disconnected.

Use saved T1 traces as a separate reality check. The hardware clock is irregular, the shell and internal stabiliser do not share one reference, and the [rotated run](../frankenbolt-drift/README.md) changed heading dispersion without identifying downhill. Preserve frame transforms. No deployment, no change to the BOLT catalogue and no claim that emergence has been demonstrated.

Run the design audit from the repository root with `python frankenbolt-horizon/check.py`. It loads Mendel's existing forecast genome, computes static geometry, memory sizing and synthetic carrier checks. No closed-loop performance is inferred from this audit.

