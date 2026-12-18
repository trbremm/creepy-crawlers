# Pandora from A to Z

**Architecture decision and implementation plan · 14 December 2026**

Pandora receives a want or need and owns it until the original question has
an answer or a specific reason to remain open. The hive helps her take the
question apart. Mendel works on genomes. The living brain learns what this
body can do. These are responsibilities that existing projects can share.

[Project survey and replay](../log/2026-12-14/0000-pandora-pipeline.md) ·
[Foundational tests](CREATURES.md#division-of-responsibility) ·
[First body and Mendel plan](T1_BODY.md)

~~~text
Owner's words                         Experience the brain cannot explain
      └───────────────────────┬──────────────────────────┘
                         Pandora
               preserves purpose and limits
                   ↕                ↕
        Hive                         Needs and evidence
        decomposition                earlier attempts, conflicts,
        translation, tools           prerequisites, open questions
                   ↘                ↙
            Wants sheet → capability plan
               │          │            │
         already works    │        cannot tell yet
           use and test   │        seek evidence or help
                    missing capability
                          ↓
            Mendel ↔ genome bank and language
                          ↓
             grow → compare → retain or revert
                          ↓
                developed volume + state
                     ↕             ↘
                 body and world     persistent gap → Pandora
~~~

There are two timescales. During life, each sensation can change the next
action without asking the hive anything. Between experiments, Pandora can
obtain help, build tools and grow a candidate. The organism can continue
with its last verified brain while a question is open. An explanation
from the hive never becomes an extra sensory channel.

## From a question to a public illustration

Capture the graphic need with the experiment. Every new study draft
asks which subjects to show, how they relate and how to describe the
drawing to a reader. Keep unsupported pictures open in the draft.
At delivery Mendel validates the brief, DaVinci positions the parts,
Escher draws and Argiope places the result in both directories and
the lab. Pandora records the plan and image fingerprint with the
study. These artists have no behavioural vote.

Follow the [graphics contract](../argiope/README.md#experiment-illustrations).
Run `python -m pandora ship build` and inspect the figure before
publication. Run `python -m pandora ship check` to verify the delivery
without writing. Neither command deploys.

## A–F · Understand the want before choosing a mechanism

| Step | Pandora's responsibility | Evidence that permits the next step |
|---|---|---|
| A · Accept | Receive the owner's words or an internally signalled discrepancy. Preserve source, context, constraints and stopping point. | One durable request with its original wording or trace reference. Distinguish an owner request from a detected need. |
| B · Bring back experience | Retrieve earlier attempts from [Needs](needs.py), the notebook and the relevant body history. | Related cases retain separate identities. A similar phrase alone cannot close a need. |
| C · Clarify | Ask the hive to separate the desired outcome, what must remain true, what can change and what is unknown. | Two readings that imply different experiments become a concrete question. Preserve playful exploration as a valid goal. |
| D · Decompose | The hive works backwards from the receiver. What can this body sense? What matters to it? What would it want? Which consequences could it distinguish? | A small dependency graph. Each edge names what must cross it and who can use it. No first action or solution is prescribed. |
| E · Examine assumptions | Ask whether the body, spatial arrangement, timing, symmetry or an existing skill already performs each job. | For each proposed mechanism name a simpler rival and the observation that would eliminate it. |
| F · Fix the test | Write the prediction before running. Reserve fresh cases. Ask a second reader to derive expected outcomes from the original intent. | A pair of situations that require different responses, one paraphrase that preserves the answer and one that changes it. |

“I think exploration should be the first want” leaves open
whether surprise or learning matters. Give both the same unpredictable
flashes and a repeatable dim change. Then make waiting informative.
The current interpretation favours learning progress. The test must let
that interpretation fail. A fixed sequence of movements would answer a
different question.

## G–L · Decide what actually needs building

| Step | Owner of the work | Output and check |
|---|---|---|
| G · Ground the body | Pandora and hive tooling | A body card with measured and assumed channels kept apart. Declare units, reference frames, delay, missing data and limits. Keep simulator truth private. |
| H · Hand back the meaning | Hive translator, checked by Pandora | A wants sheet without implementation names. Reuse the existing language ladder. Each line identifies senses, needs, effect, consumer and a case that exposes a wrong reading. |
| I · Inspect the shelf | Pandora with the Librarian | Use the [Librarian](../librarian/ROLE.md) to name the earlier study, relationship and deciding check. Search by operation. Check a real input, swapped input and disconnected path. A named module remains on the shelf until a downstream result changes. |
| J · Join the parts on paper | Pandora | A capability plan bound to the exact sheet. Mark each supplier as demonstrated geometry, learned volume, provisional reference or open gap. Check sign, range, timing, density and readout. |
| K · Keep the smallest question | Pandora | Choose the first uncertain edge whose answer would change the next experiment. Stop with an observation if that satisfies the request. |
| L · Locate the missing supplier | Pandora | Reuse a working part. Ask the hive for an instrument or translation if evidence is missing. Request a school for a missing learned operation. Ask Mendel for a genome operation only where development is necessary. |

Preserve the distinction between **a missing tool**, **a missing word**,
**a missing ability** and **an unobservable cause**. A missing logger needs
a tool. A roll the language cannot express needs a reader and a word.
Learning the consequences of rolling needs experience. Identical histories
with different hidden causes require uncertainty or a new observation.

## M–R · Grow on demand

| Step | Owner of the work | Output and check |
|---|---|---|
| M · Mendel examines lineage | Mendel | Find the closest usable recipes and actual readers. Identify the smallest operation worth trying. Record parents only when known. |
| N · Name any missing distinction | Mendel with hive translation | Compare two histories the current representation merges. Record unexpressible fields. Follow the registry's admission rules before extending its language. |
| O · Offer candidates | Mendel | Return a versioned declarative genome, parent difference, expected change and invariant. Include unchanged parent and simpler alternatives. No executable instructions, opening direction or hidden policy. |
| P · Prove the translation | Independent language checks | Check form with the applicable CUE definition and project judge. Flip a field, grow, read it back, compare with the original want. Report every field dropped or merely carried. |
| Q · Qualify the build | Compiler and schools | Lower through an existing interpreter to a live field board. Record growth, weights, ports, delays and state. Refuse missing kernels. Test isolated reactions before integrating them. |
| R · Run alongside the parent | Pandora's test harness | Compare frozen candidates on matched fresh histories. Keep tests hidden from the writer. Record cost, failures and old skills. A failed candidate leaves the current individual intact. |

A genome may describe development, local plasticity and the initial drive.
It cannot encode an answer sheet. A school may teach a reaction. The
creature decides how to pursue it in this body. A compiler that can build
an exact scalar circuit has demonstrated a compiler operation. To credit
the brain, trace the live field that performs the job.

## S–Z · Live, test and ask again

| Step | Owner of the work | Output and check |
|---|---|---|
| S · Separate the brain | Runtime | Remove the hive, saved replies, scripts that decide, and behavioural lookup tables. Cold start, continue and restore state. Count attempted model calls, including from child processes. |
| T · Try a closed loop | Living brain in a twin | Predict before acting. Choose, wait or abstain. Let movement change the next sensation. Repeat with altered friction, delay, lighting and actuator mapping. |
| U · Understand the cause | Independent evaluator | Remove, swap and restore the proposed supplier. Change the index while holding values fixed, then change the selected value. Verify what actually reaches the next receiver. |
| V · Verify readiness | Pandora and operator | Review failures, uncertainty, transport timing, budget, stop path and rollback. Earn separate approval for a specific physical test. A simulation result grants none. |
| W · Witness the body | Brain, host and owner | The brain issues motor intent. The host can limit or veto it. Compare intention, delivered command, onboard observations and independent physical evidence. |
| X · Examine the surprise | Brain and evaluator separately | Keep the unexpected trace. Did the brain detect its own error? Did an evaluator alone see it? Did the information change a later prediction or choice? |
| Y · Yield a result | Pandora | Report mechanism, behaviour, uncertainty, cost, failures and one replay the owner can change. Return unsuccessful candidates to the laboratory. Record useful recipes with Mendel and integrated evidence with DARWIN. |
| Z · Close or reopen | Pandora | Retest the original goal before closing it. Restore the prior individual on regression. Attach an unresolved dependency to its parent, then re-enter at A with the smallest new need. |

## Recursive growth without runaway work

Use the existing Needs record as the root. Preserve the exact goal and
operation across attempts. Add a linked child only if resolving it can
change the parent's test. Save the observation, expected and actual
effects, alternative explanations, missing port, next test, budget and
reason to stop. Reject cycles and reuse an existing unresolved prerequisite.
A corrected goal requires a new comparison of every affected link.

Start each investigation with a finite trial, time and growth budget.
At exhaustion, a safety hold, indistinguishable histories or a missing
supplier, retain the evidence and name what would reopen the question.
A translated suggestion never marks a need resolved. A tool request
ends with a tested tool. A curiosity can end with a beautiful observation.
A claim of a new brain capability requires the full causal and behavioural
checks. Retain the same individual's learned state across a successful
upgrade, or explicitly report a new individual.

## What to build first

1. **Pandora intake.** Connect the existing Needs ledger to the wants
   sheet and plan. Keep source, corrections and evidence addressable.
   Test one ordinary request, one internal discrepancy and one ambiguous
   request. Check that the last produces a question before growth.
2. **T1 body description and Mendel reader.** Reconcile the versions
   identified in the [survey](../log/2026-12-14/0000-pandora-pipeline.md).
   Write the first truthful roll contract and show where it cannot compile.
3. **First living distinction.** Run the [matched movement histories](T1_BODY.md#first-experiment).
   Give priority to a narrow memory that changes a prediction. Extend to
   curiosity and motor choice only after the field supplies that memory.
4. **First recursive improvement.** Let one real field failure generate a
   request. Follow it through the writer, growth, comparison and return.
   Retest the parent with the hive disconnected. This is the first
   end-to-end demonstration to aim for.

## Offline T1 run

Use a fresh output directory with the local hive, Python with NumPy,
Node and the private T1 recording ledger available.

~~~powershell
python -B -m pandora grow "Can Pandora remember if a delivered roll actually moved T1 once he has stopped?" --test travel-memory --out spawn/local/t1-travel-new
python -B -m pandora verify spawn/local/t1-travel-new
~~~

`--test travel-memory` explicitly chooses the approved experiment.
Omit it for a bounded classification attempt. Use `--intake-only` to
stop before school, `--from-need ID` for a related unresolved question,
and `--body T1` when the request omits the body name. Earlier T1
comparison routes require `--reference`. Verification reuses the saved
translation, checks the local recordings and regenerates the comparisons.

Read pipeline.json for each stage, sheet.json and plan.json for the two
open jobs, and seed-1.json through seed-3.json for parent, candidate,
weights, interventions and replays. The experiment is separate from the
plan's supplier count. A successful screen leaves both gaps open pending
independent qualification. The grammar and roles are bounded. The hive
can propose a comparison. Pandora supplies the test template. Mendel
can change the delay. The evaluator initiates the retry and reports the
remaining gaps. No motor path exists in this experiment.

[First run, counterexamples and limitations](../log/2026-12-14/0000-pandora-first-pipeline.md)
