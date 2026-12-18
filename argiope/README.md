# Argiope

[Open the library](../docs/argiope/index.html). Search for **spark**, open
the checkerboard and put one extra tick on the first link. The lab records
the control. Follow the connection to the newborn and reverse a spring.

The [homepage](../docs/index.html) and library use the same validated entries.
Pandora fills the library slot in the homepage layout on each build. Capturing
the page strips the generated list so withdrawn studies cannot linger there.
The guided tour keeps links to the original five levels.

## Explore studies

Choose **Explore studies** and answer, skip or undo a question. The guide
compares shipped records by part and evidence type. It orders questions
by the largest group that could remain. Above 128 candidates Argiope
filters and ranks the full set, then asks the recursive hive to check the
best question on two studies that answer it differently. It stops asking
when the records tie or the hive budget is exceeded. Text search still
works without the hive. Answers stay in the tab and are never saved.

Choose two studies to compare their controls and limits before revealing
a result. The second list includes every shipped study. Explicit links
and shared part names put possible comparisons first. This does not imply
a shared mechanism.

The lab shows Insight's dependency check or the missing steps. On the
[Genesis reader](../docs/argiope/genesis-address.html), switch the mesh
name on and off to compare conflicting pairs of observations. Pandora
computes both readings during delivery from the cited records. No model
or local workbench is needed on the hosted site.

## Write once

1. Start a notebook entry with `python log/new.py "Your question"`. Keep
   the printed log and matching `experiments/<date>-<entry>.json` together.
   For an existing notebook use
   `python -m pandora ship new log/YYYY-MM-DD/HHMM-name.md --title "Your question"`.
   A single investigation can cite several logs in one genome.
2. Fill the draft using [a record](../experiments/one-description.json),
   [the clock](../experiments/slow-link.json) or [the heading model](../experiments/first-heading.json).
   Fill the [graphics brief](#experiment-illustrations) before shipping.
   Leave unfinished studies in draft. A negative or inconclusive result can ship.
3. Set phase to `ship`. Run `python -m pandora ship build` from the root.
   Open the local library and exercise the controls. Commit the sources,
   genome, changed pages, catalogue and site registry together.
4. `python -m pandora ship check` checks without writing. CI uses the same
   delivery through `python docs/tools/site.py check`. No command deploys.

Review an experiment before shipping with [Insight](../insight/README.md).
Use `python -B -m insight experiments/one-description.json` for its dependency order and open questions.

## Experiment illustrations

Every new experiment draft includes a graphics brief. Describe what
the viewer needs to see with two subjects, their relationship and
a short accessible description. For example, a steering experiment
could ask for this composition.

```json
"graphics": {
  "subject": "fly",
  "relation": "approach",
  "partner": "lamp",
  "alt": "A fly climbs toward a lamp."
}
```

Choose either subject from fly, fish, spider, bug, shell, hopper,
octopus, sphere, web, lamp, waves, cells, cell or book. Relations are
approach, compare, exchange, connect, orbit and orient. Orbit uses
the clock's initial cells and delay when available. Orient uses the
heading dial. Other compositions illustrate the idea. They do not
predict or measure an outcome. A missing form needs a reviewed pen
and bounds before shipping. Keep the study in draft in the meantime.

Alternatively use `"graphics": {"sentence": "A spider is approached by a fish."}`.
The caption doubles as alt text. Preview the binding offline with
`python -m pandora ship describe "A spider is approached by a fish."`.
For several briefs use `python -m pandora ship describe -` with a JSON
object mapping unique card IDs to captions on standard input. Unresolved
phrases return one question with all affected IDs and a nonzero exit.
Use public synthetic captions only for shared examples.

To teach a phrase, add a unique ID to [phrases.json](phrases.json).
Give it a shipped study ID in `study` and a reviewed `sentence` naming
its two distinct forms. For example, the passive fly lesson puts the
lamp first. The reader infers which noun takes which role from the
study's explicit graphics. Captions cannot teach from other captions.
Only the intervening words generalize, with optional English articles,
case and a final period. Keep conflicting examples visible for review.
Use the explicit four-field brief for exceptions. Check the credited
examples under `illustration.examples` in the generated catalog.

[DaVinci](../bodygen/davinci.py) lays out the pieces and
[Escher](../escher/illustrate.py) draws with the local SVG pens.
These are procedural adapters. No model service, browser or creature
action is needed to generate art. The illustrated cards, lab figure
and catalog receipt all come from `python -m pandora ship build`.
Review the actual SVG in the lab and change the source brief to revise
it. Keep generated files in the commit. The site check catches drift.
If Insight reports a stale shelf for a previously verified study,
review the source changes and replay `python -B -m pandora insight --grow`
before building. Existing site instruments keep the cards in their
page genomes. A website build is local and never deploys.

## Connect a study

Follow the [Librarian](../librarian/ROLE.md) before publishing. The
[research body](research-body.json) joins studies across the site. Its
questions appear in both labs. The optional author list `related` retains
directional references. A bare ID cannot replace a comparison. Try the
[interactive body](../docs/argiope/play.research-body.html).

## Experiment genome v1

The filename stem is the stable id. Use lowercase letters, digits and hyphens.
Use version 1. The notebook and measurements remain the scientific record.

| Fields | Meaning |
|---|---|
| title, question, status | Use lead, comparison, demonstration or inconclusive. The generator cannot qualify a part. |
| instrument, initial | Choose a trusted adapter below and its starting conditions. |
| mechanism, parts | How the part works and an ordered list of searchable component names. |
| try, observe | One intervention a visitor can make and the signal to watch. |
| prediction, control, procedure | What could fail, the distinguishing comparison and a recipe including seeds or a replay command. |
| claims | Rows of three strings giving observation, result and scope. Include counts and failed predictions. |
| limits | What was supplied, what remains untested and missing capabilities. |
| sources | Existing public repository paths to notebooks, code or data. SHA-256 fingerprints use LF line endings. Set source_revision to a full commit for durable links or use main for current work. |
| related | Other shipped ids. Evidence links can run both ways. |

The default **record** takes `{}` and produces a lab, a library entry and
a toy. [Bindings](bench.py) can reuse an existing instrument or choose a
reviewed comparison with its cited data. An unbound record gets a puzzle
about its claims. This tests recall of the evidence only. A shared toy
illustrates a mechanism and need not reproduce the study's measurements.

Pandora also generates **site** studies from registered public instruments.
The original page genome owns the toy, URL, labels and settings. Add the
part and a specific challenge in [studies.json](studies.json). List supporting
pages there separately. These demonstrations never confer a measured result.
Run `python -m pandora ship inventory` for counts, drafts and local notebook
paths without a direct citation. Review those paths before writing a study.
A notebook may contain several investigations or none. It is never published
by discovery alone. Run `python argiope/check_benches.py` with Playwright and
Edge to check each generated comparison and reset at both widths.

**clock** takes even cells 4–16, boolean slow and integer speed 1–12.
**heading** takes dial and move in degrees 0–359, secs 0–8 and after 0–20
in whole seconds at start. The live controls also allow fractions of a second.
The two original URLs remain canonical. More studies can reuse either
instrument with their own initial state. A missing instrument stays an
explicit gap. Never use a presentation script to stand in for a live brain.

## Where to change a rule

- [Mendel](../mendel/experiment.py) validates this description separately
  from developmental genomes. It accepts no code from a study.
- [Pandora](../pandora/ship.py) checks the collection, gathers evidence,
  fingerprints dependencies and hands the delivery to Argiope. Missing
  sources, references to drafts and obsolete generated pages stop a build.
  Retire obsolete pages deliberately after checking incoming links.
- [Argiope's genome](genome.json) governs shared labels and report order.
  Set layout to `mechanism-first` or `evidence-first`.
  The [renderer](render.py) uses the site's reading and toy conventions.
  The library and reports also work from disk without a server.
- A genuinely new instrument needs a reviewed control contract in Mendel,
  a matching template, drawing and runtime in the adapter registry, and
  an intervention test. Reuse an existing mechanism where possible.
  The website never modifies a creature genome or decides how it moves.
- `python -m unittest argiope.test_ship` exercises the boundaries.
  `python argiope/browser_check.py` opens the actual pages at two widths
  with Playwright and Edge on Windows or Chromium elsewhere.
  `node docs/frankenbolt/heading-check.cjs` compares the original numerical
  engine against the saved Python predictions.

## Existing instruments and other site pages

Each established page has a version 1 page genome under `experiments/site/`.
Find its id by URL in [site.json](site.json). For example, edit
[the feedback loop](../experiments/site/site-volume-smooth.json) to change
its words, numeric starting values or landing card. Each `routes` entry
describes one address. Aliases share an instrument. The trusted
[layout](instruments/site-volume-smooth.tpl) contains markup, runtime code,
links and slots. Numeric values are strings to preserve the original spelling.
The script list must match the layout. Keep executable changes in code review.

- Edit the genome directly for a text or setting change. For structural
  changes edit the matching template as well. Add journal lines to
  `argiope/instruments/site-journal.tpl`.
- Python builders can call `pandora.ship.write_pages({"volume/smooth.html": html})`
  with one or several registered outputs. This captures the reviewed layouts
  and genomes and ships the site once. Check the diff before committing.
- For a separate HTML-producing experiment, run its writer first. Review its output
  and run `python -m pandora ship capture site-volume-smooth` with that
  instrument's id. This replaces its genome fields and trusted layout from
  the reviewed HTML, preserving route metadata. Start from a current build
  so you keep any pending genome edits. Never capture untrusted HTML.
- To register another custom instrument, add its unique id and output in
  `argiope/site.json`, append its routes to the order and call
  `argiope.capture.capture(key, html, routes)` from the experiment writer.
  Supply the route metadata described in [SITE.md](../docs/style/SITE.md).
  Pair new research with a notebook genome as above.
- Run `python -m pandora ship build`. Pandora rebuilds all HTML, the registry,
  navigation, library and catalogue from source. Check in both sources and
  outputs. A manual change to a shipped instrument stops the build until
  reviewed. The catalogue records digests of the layout, genome, output and
  direct local script dependencies. It does not track transitive imports.

The historical pages preserve the claims and comparisons their authors wrote.
A page genome supplies presentation and settings. It cannot supply missing
research evidence. Redirects, fragments and the home page also have genomes
and stay out of library search.

For scripts with measured JSON, use **pandora.ship.refresh_data** with the
site path and named serialized values. See the [courier writer](../volumes/build_courier_toy.py).
The lab, water, BOLT, hive, couriers and colonies have explicit data slots
in [Mendel](../mendel/page.py). Their writers update the measurements while
preserving the shipped runtime. Change instrument code in the reviewed layout
when the runtime itself changes. Review data destined for rich HTML as code.
The material collection rebuilds from the saved genomes by default. Its
optional --recapture-archives mode needs the original local project folders.

### Practise a stroke independently

DaVinci's [caption reader](../bodygen/brief.py) binds roles. Its
[composition](../bodygen/davinci.py) supplies the divider and approach
paths. Escher's [practice strips](../escher/linework.py) supply the
width and repeated lengths of ink and paper. Try changing both trail
rows to `###..###..###` and rebuilding locally. The trail gets denser.
Restore the original strips before checking the reference.

Run `python -m escher.check_linework` with Playwright for the independent
diagonal test and the [reversed captions](../escher/roles.png).
The strips are synthetic, aligned and uniform. A run counter extracts
the pattern. The browser handles direction, curvature and rasterization.
