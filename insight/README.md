# Insight

Run from the checkout root. Insight reads Argiope experiment genomes and
Pandora's live local catalog. The default audit runs no experiments. Growth runs
only trusted local suppliers and their controls. No language model or network
is needed. Use a full checkout so absent files are meaningful.

    python -B -m insight
    python -B -m pandora insight experiments/genesis-address.json --check
    python -B -m insight experiments --details
    python -B -m insight --json

A single file prints its questions and plan automatically. The default crawl
includes nested JSON under experiments, excluding the site layout directory.
Select another directory containing just definitions to review it separately.
Paths are relative to the checkout. Normal reports exit 0 even with findings.
Use --check for exit 1 if any review is open. An invalid shelf or missing
scan path is a tool error. --shelf accepts another checkout-local bindings file.

## Grow and replay the shelf

Use a full checkout with Python, NumPy and Node (tested with Node 22).

    python -B -m pandora insight --base
    python -B -m pandora insight --grow
    python -B -m insight --verify
    python -B -m insight experiments/slow-link.json

The first command disables generated recipes. The second searches the
whole corpus and saves [the derived shelf](grown.json) only after a fresh
Python process reconstructs the same result. The third rebuilds and compares
without writing. Both commands also support --json. The last command prints
the resulting dependencies in build order. --check still asks about reader
evidence and can fail even after a successful rebuild.

1. Insight checks the description, cited sources and requested part names
   against the supported [domain contracts](growth.py). A new ID can reuse
   the same contract. Existing manual studies keep their bindings.
2. [Pandora](../pandora/recipe_hive.py) works backwards from an output.
   It composes alternative providers for each required input, shares a
   dependency across branches and rejects cycles and inconsistent producers.
   Insight reuses identical contracts from [the original shelf](shelf.json)
   and checks every candidate against the local registry.
3. [The recursive hive](../docs/recursive-hive/core.js) asks for an
   observation where candidates differ. Try removing the cut observation
   from the two player predictions. Intact accuracy alone leaves a tie.
   Every available observation must agree, even after only one candidate
   remains. Ambiguity and contradictions stop the write.
4. Insight serializes the selected graph, reconstructs the operations from
   the trusted supplier list and runs separate controls. It checks other
   ring sizes and a severed loop, or a fresh HighLife board, a second cut
   and agreement with the original writer. Only the tested graph is saved.
   See the [experiment log](../log/2026-12-18/0908-insight-growth.md).

The generated file extends the original shelf during ordinary scans.
Fingerprints detect changes to the recorded inputs and implementation
files. They do not authenticate a checkout. If stale, use --base to inspect
the original audit, review the change and run --grow to test again.
Growth refuses to drop previous entries or change a binding silently.
Keep manual work in shelf.json. A custom --shelf is read alone.

To support another family, add small trusted operations in
[suppliers.py](suppliers.py), declare the evidence and part vocabulary
in DOMAINS and provide distinguishing probes plus an independent control
in growth.py. Add tests for a successful rebuild and a broken input.
No study procedure, inferred import or remembered command is executable
authority. The search covers combinations of supplied operations.
The primitive search below also composes numerical expressions. These controls cover specific
outputs and do not qualify a new creature capability.

## Which operation did the clock need?

    python -B -m pandora insight --primitives
    python -B -m insight --primitives --json

This read-only trial removes the original flash interval reader. The
[learner](../pandora/primitive_search.py) receives five labelled number
pairs. It searches expressions made from the two input columns, addition,
multiplication, negation and absolute value, with at most three operations.
Four candidates agree. One would turn a backwards arrow forwards.

[Transfer](transfer.py) gives each candidate to a second search as an
available operation. That search sees four springs from cloud 1, each
with three pairs of coordinates, a length and a measured axis component.
It can also divide by a column. The hive asks which measurement separates
the competing programs. Look at discovery.joint.questions in the JSON.
Question 1 is the second row, counting from zero. The height measurement
in the first row was already given.

The selected pair operation supplies both the alternative clock and the
normalized spring readout. The test checks the latter on clouds 2 and 3
with reversed and mixed orientations. It compares calculated headings
against Mendel's existing law. No live animal is trained. The supplied
recurrence and arrow network remain scaffolds.

Run --grow to save both programs and their recipe graphs in grown.json.
The original clock binding stays available for comparison. Look in
proofs.heading.discovery for the programs and proofs.gaps.alternative
for the second clock route. --verify rebuilds everything offline.
These are bounded searches. Grouping by outputs on a small integer grid
can hide differences elsewhere. A failed search without the first program
only tests the second search's smaller instruction budget.

## Three independent questions

1. **Is the study described?** Insight checks the [experiment schema](../mendel/experiment.py),
   nonempty fields, common placeholders, local evidence paths and shipped
   relations. Drafts are also tested against the complete field requirements
   in memory. An incomplete draft is still safe to save. The author judges
   whether the prediction is actually falsifiable and the procedure adequate.
2. **Can we trace a build plan?** Each part must have a recipe and an
   expected output. Insight resolves computational suppliers through
   Pandora's registry, checks the named outputs at each join, and lists
   dependencies before consumers once per study. Unmapped means no explicit
   binding. Blocked means some dependency or contract is missing or invalid.
   Mapped means static coverage of the declared steps. No dependency
   installation, signature check, execution or scientific verification
   is implied. A guide or name match cannot satisfy a computational port.
3. **Can a reader use the proposed distinction?** Insight reuses
   [Pandora's comparison](../pandora/DISTINCTION.md). Two records that
   look identical to a reader but have different outcomes are a witness.
   Add a field and repeat. If the affected records become unique the
   explanation remains untested. If a collision persists, ask for another
   distinction. A clean comparison only covers the supplied observations.

In [Genesis](../experiments/genesis-address.json), the tick and the number
of distinct waves hide nine opposing pairs. Adding the mesh name separates
them, with twelve comparisons left. At tick five the two meshes both have
24 distinct waves but yield 0 and 24 usable single addresses. The name
separates these observations without explaining the underlying cause.

## Bind another study

Keep the existing experiment genome unchanged. Extend [shelf.json](shelf.json)
with entries like these. The study key must match the genome ID and every
part name must match the corresponding item in parts. Pick an existing
recipe before adding one. A supplier may be shared across studies.

```json
{
  "version": 1,
  "recipes": {
    "fit": {"operation":"playground/highlife/readout.py","provides":"linear-reader","requires":{}},
    "patches": {"operation":"playground/highlife/train.py","provides":"teacher-examples","requires":{"fit":"linear-reader"}}
  },
  "studies": {
    "my-study": {
      "parts": {"Examples":["patches","teacher-examples"]},
      "reader": {"source":"study/trials.json","keep":["tick","code"],"restore":"arm","target":"correct"}
    }
  }
}
```

The reader file must be a cited local JSON array up to 4 MB. For nested
records add a rows field naming the array in each object, as in Genesis.
Choose 2–256 observation rows with homogeneous scalar fields. Use independent
field names. Count repetitions on the whole group. Never put the expected
answer in the retained address. Source revisions remain provenance in the
genome. Insight examines the current files, without fetching older versions.

Recipe names are shared across the shelf. An edge declares the particular
output the consumer needs. Cycles, paths over 32 recipe levels and oversized
plans are reported as gaps. Related studies are citations, never automatic
dependencies. A repeated part label like “Colony” could hide different
implementations. Inspect the cited scripts first. JSON hints include possible
local Python imports, capped at 64 scripts per study and 1 MB per parsed
file. This is a static search. It can include conditional imports and miss
dynamic calls, foreign runtimes and data dependencies. Declare those joins
explicitly where relevant. Candidate lists never authorize execution.

Run the cut, restart and delivery checks with
`python -B -m unittest insight.test_primitives insight.test_growth insight.test_insight pandora.test_recursive_lab argiope.test_ship`.
