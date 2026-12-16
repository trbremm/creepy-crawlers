# Body ports for growing brains

[Ordered channels](body_ports.json) · [Touch replay](body_ports.py) · [Research record](../log/2026-12-13/1918-which-body-ports-should-a-genome-inherit.md) · [Genome language](GENOME_LANGUAGE.md)

Start with **two places to feel a tap and one way to move**. A ciliated cell gives us a remarkably small design. Tap its front and its cilia briefly reverse. Tap its rear and they beat faster in the usual direction. Can a growing circuit discover both responses through the same motor wire?

**[Play all five bodies](../docs/volume/bodies.html)** · [Integration evidence](../log/2026-12-13/1928-five-grown-brains-meet-five-bodies.md)

The studies below establish the biological starting points. The channel counts, names, scaling and divisions of labour are design choices. Real Paramecium performs its trick without neurons. Here we give a simulated swimmer a little neural circuit to explore what it takes to reproduce it.

## What actually grows

The [runner](../docs/volume/bodies.js) uses the [bud engine](genome_buds.cjs) directly in Node. The browser bundle carries the same `cell`, `bud` and `dock` functions and the JSON manifest so the page works offline. There is no dependency on the separate Python compiler, transcript reader or colony simulator.

One founder buds upwards, then forwards. The first daughter inherits a phase that stops further budding. The second can repeat the operation. The body sets the length budget at two, three, three, two or five columns in table order. Development ends before movement. Cell addresses select a hand-written set of coefficients in `designs`. A coefficient can pass a signal only across a contact that the engine actually formed. A receptor reads its named terminal, a motor daughter reads the preceding tick's messages, and a signed tap selects each actuator. Some cells have a tonic bias or retain their own activity. There is no selection, training or ongoing metabolism in this version.

Try changing just the docking reach. From the repository root run this in Node.

```js
const {create} = require('./docs/volume/bodies.js')
for (const wire of [2, 1.5]) {
  for (const x of [0, 395, 265]) {
    const sim = create('ciliate', {growth: {wire}})
    Object.assign(sim.cue, {on: true, x, y: 186})
    sim.tick()
    console.log(wire, x, sim.tick().raw.beat)
  }
}
```

Shortening the reach removes the diagonal from the rear receptor to the beat cell. Cruise stays at +0.400 and front contact still gives −0.922. Rear contact drops from +0.952 to the cruising rate. The four cells grew in both cases.

### Builder handoff

- Use `grow(kind).step(senses)` for a fresh stateful reader of named values. Each reader starts empty. To replay a body, call `create(kind)`, set its `cue` and call `tick()`. Copy readings before the next tick. Each instance owns its own time and state. `before`, `raw`, `drive` and `after` expose the join. The toy displays input and drive for the same tick.
- Units are model ticks and board pixels. The board is 720 × 372. Probe pressure falls linearly to zero at 48 pixels. Light and odor use inverse quadratic attenuation with half-strength distances of 230 and 120 pixels. Normalized bend sets up to 0.64 radians per worm region. The food probe is replenished and also presses the skin. Pump rate modulates intake within 24 pixels. Optional chemical and need ports remain future extensions.
- The body supplies ciliary propulsion, passive recoil, gliding, the larval crawl rhythm and pumping. Worm thrust approximates a travelling wave using the signed area swept by adjacent bends. The neural circuit generates the bends. The board wraps at the edges. These shortcuts limit what can be inferred about real animals.
- Run `node volumes/check_bodies.cjs` for the causal comparisons, `node volumes/build_bodies.cjs --check` for kernel parity and `python volumes/check_body_page.py` for the offline UI with Playwright and Chrome. After changing the kernel or JSON, rebuild with `node volumes/build_bodies.cjs`. Changes to `designs` are already shared by both runtimes.

## Choose a body

Each row is a complete starting socket. Braces expand in order. The JSON arrays give the exact wire order. Inputs are readings available to a brain. Outputs request physical effort. The last column belongs to the observer.

| Model | Inputs | Outputs | Something to watch for |
|---|---|---|---|
| Ciliate, 2 in / 1 out | `touch.{front,rear}` | `beat` | Does the same tap at opposite ends produce different changes from cruising? |
| Polyp, 3 / 3 | `touch.{oral,middle,basal}` | `shorten.{oral,middle,basal}` | Can a local disturbance recruit the whole column? |
| Flatworm, 2 / 3 | `light.{left,right}` | `glide`, `pull.{left,right}` | Does a head sweep help when both eyes read the same? |
| Larva, 2 / 3 | `odor.head`, `head_angle` | `pull.{left,right}`, `crawl` | Does the larva sample again before committing to a turn? |
| Nematode, 7 / 9 | `touch.{front,rear}`, `bend.0…3`, `ingestion` | `dorsal.i`, `ventral.i` for each i from 0 to 3, then `pump` | Can a bend propagate? Does movement slow only after food actually enters? |

## What nature supplies and what we simplified

**Ciliate · Paramecium.** [Naitoh and Eckert](https://pubmed.ncbi.nlm.nih.gov/5768366/) found opposite electrical responses at the two ends and different effects on ciliary beating. Combine direction and frequency into one signed drive. Positive gives normal beat, negative reverses it, magnitude sets rate. The body coordinates individual cilia. A straight swimmer can back away and speed up. It will need asymmetric mechanics or another motor channel to choose a new heading independently.

**Polyp · Hydra.** [Local stimulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC8324302/) elicited contractions with sensitivity generally falling toward the foot. [Muscle imaging](https://pubmed.ncbi.nlm.nih.gov/31130460/) shows both muscle layers can participate in longitudinal contraction. Divide the column from mouth to foot into thirds. Each drive recruits shortening in one third against passive recoil. The body couples adjacent regions mechanically. Keep the drives independent so the circuit can discover synchrony. Start with equal sensor gains and test the observed sensitivity gradient separately.

**Flatworm · Dugesia japonica.** [Changing the eyes' shading](https://pmc.ncbi.nlm.nih.gov/articles/PMC6155068/) disturbed orientation away from light. Head movement changes the comparison between eyes. Give each eye its own directional aperture. For a first toy, multiply incident intensity by the positive part of the cosine to that eye's axis, with axes 45° either side of forward. This angle is adjustable. [Ventral cilia support gliding](https://pmc.ncbi.nlm.nih.gov/articles/PMC9797031/). Use one drive for their rate and two opposing head pulls for steering. The brain gets neither lamp bearing nor a precomputed brighter side.

**Fruit fly larva · Drosophila melanogaster.** [A single functioning olfactory sensory neuron on one side sufficed for steering during runs](https://pubmed.ncbi.nlm.nih.gov/24592220/). In a separate [temperature navigation experiment](https://pubmed.ncbi.nlm.nih.gov/21858019/), asymmetric anterior muscle contractions produced head sweeps. Put the odor sampler on the moving tip. Give it a joint angle sensor as a modelling convenience. The body supplies a crawling wave whose rate the brain controls. Deciding when to sweep, remembering a previous sample and interpreting the change remain open jobs. A single odor reading cannot distinguish a rise from 0.2 to 0.5 from a fall from 0.8 to 0.5.

**Nematode · C. elegans.** [Gentle touch circuits](https://pubmed.ncbi.nlm.nih.gov/3981252/) and [selective stimulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3032981/) distinguish front and rear responses. [Bend feedback](https://pubmed.ncbi.nlm.nih.gov/23177960/) helps propagate movement. Approximate the continuous body with four bending regions, head first. Opposing muscle drives shorten their own sides. No travelling wave is supplied here. The [pharynx pumps food](https://www.ncbi.nlm.nih.gov/books/NBK116080/) and [NSM detects ingestion](https://pubmed.ncbi.nlm.nih.gov/30580965/). Let the body cycle the pump at the requested rate. An empty pump stroke gives zero ingestion. This separates trying to eat from succeeding.

Optional nematode inputs are local temperature, salt concentration, oxygen and carbon dioxide at the head. [Some sensory neurons respond to several of these cues](https://pubmed.ncbi.nlm.nih.gov/21435556/). Separate ideal probes make it easier to remove one cue at a time. A shared, adapting receptor would be a different experiment. Any feeding body can also expose `need` as one minus its reserve fraction. This supplied estimate of depletion can stay high immediately after a small meal.

## Wire a body to a growing population

1. **Place the terminals before growth.** Give each channel an immutable name, direction, body location and range. Mount paired terminals on their own sides and repeated terminals in anatomical order. Copying neural tissue creates new potential connections. It leaves the physical terminals in place. Start with one receptor per input and one motor endpoint per output. Let growth determine which cells connect locally. The names identify wires for the builder. Cells receive only values on connected wires.
2. **Sample together at the start of tick t.** Use body coordinates. Touch is peak local normal force over the preceding step, light is admitted intensity, odor is concentration and ingestion is mass admitted over that step. Reset the two interval measurements to zero at birth. Scale each physical quantity by clipping `(x - low) / (high - low)` to [0,1]. Freeze and record bounds and tick duration per world before comparisons. Use zero as the lower bound for touch and ingestion. Angle and bend are signed fractions of the joint limit, positive left and dorsal respectively. No automatic changes, derivatives or memories are sent.
3. **Advance once and latch all outputs together.** Begin with zero activity. Sum connected signed contributions per motor, then clip to [0,1] except for beat in [−1,1]. Disconnected motors rest at zero. Zero drive releases effort. It cannot cancel inertia. For a simple joint use left minus right, or dorsal minus ventral, as signed torque in units of maximum torque. Record each side separately even when they cancel.
4. **Move, then sample again.** Hold drives for one physics step. Update contacts, pose, food intake and reserves before tick t+1. Keep target position, best action, reward and success labels in the evaluator. Log raw readings, delivered channels, requested drives and actual motion separately. Record any built-in rhythms or reflexes so a successful gait can be attributed correctly.

The larva inherits a rhythm and the nematode must produce one. To test whether a brain can grow that rhythm, replace `crawl` with repeated muscle drives and disconnect the supplied wave. Require a travelling contraction and displacement under load before crediting the brain.

### First bench check

Start a ciliate at `beat = +0.4` with identical history on each trial. Compare `[1,0]`, `[0,1]` and sham `[0,0]`. Look for a negative beat, a beat above cruise and continued cruising respectively. These are evaluation targets. Never feed their labels to the controller. Save `[1,1]` as an open observation. The single-tap findings alone do not tell us how a cell combines two taps.

Run `python volumes/body_ports.py` from the repository root to check what a reader could recover **before any movement**. Both pressures independently take 0, 0.5 or 1. Each entry below counts the best possible deterministic answers over the same nine equally weighted cases. Dominant site has three answers, front, rear and tie. Contact asks whether either reading is positive.

| Message | Distinct messages | Dominant site | Contact | Both answers together |
|---|---:|---:|---:|---:|
| Sum | 5 | 5/9 | 9/9 | 5/9 |
| Rear minus front | 5 | 9/9 | 8/9 | 8/9 |
| Sum and difference | 9 | 9/9 | 9/9 | 9/9 |

The two single numbers each convey five distinct messages, yet they answer different questions. A difference of zero covers silence, two half taps and two full taps. Keep both local readings until the job is known. A circuit can always subtract them later. This replay tests information availability only. It establishes no learned response or biological timing.

## Where this meets the existing lab

[The hunger chooser](genome_hunger.cjs) already samples scent at growing cell positions, receives a supplied binary need and can release a frozen mover with a pulse. Its cells can move their sampling sites. These proposed profiles anchor sensors to the body instead. To reuse the chooser, keep its pulse adapter explicit and report timing as its achievement. For direct control, replace that adapter with the motor endpoints above. [Tentacle drum skin](../PARTS.md) is a precedent for retaining touch location through a readout. Its pressure calibration belongs to that body.

The first live question worth trying is whether a larva can recover a useful smell comparison by moving its own head. Freeze a grown controller and replay its own odor sequence with the head locked, then let head motion change the next sample again. Compare mirrored odor fields and record the first point where the commands diverge. A successful fixed replay alone would leave active sampling unproven.
