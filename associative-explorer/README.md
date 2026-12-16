# The associative explorer

[Prediction](PREDICTION.md) · [Search](../pandora/associative_explorer.py) · [Saved measurements](results.json) · [Cold replay](../pandora/associative_audit.py)

## What is being tested?

A designer sees three parents. It tries a structural change on the strongest.
Can remembering a sequence of past edits help it spend its last two trials?
A proposal may revisit a rejected parent. The judge always chooses the
lowest mean of the two measured design errors, breaking ties by first visit.

This is an isolated search experiment over simulated T1 measurements.
Pandora generates the tables through the existing Horizon schools and Mendel
grammars. Movement combines material and correction geometry. Memory
combines frequency and window length. No creature controller was changed.
The archived tables serve as an offline test bench. Only the six visited
measurements are available to each search, with the last two proposals made
together. The examiner alone sees the other worlds.

## How to read the comparison

Each school uses eight independent random histories on the same first four
[trace training lives](../frankenbolt-horizon/transfer/TRACE.md). Each history
contains 32 six-trial lessons. Every arm receives the same experiences. Hold
out structural pairings whose row and column sum is divisible by four.
The remaining unseen set also includes pairings missed by chance. Menus
always contain the founder, two other parents and two edit columns. Each
lesson measures the leading parent's first edit and two more eligible
pairings drawn uniformly. The test removes the holdout restriction.

- Random draws uniformly without replacement from the five remaining pairings.
- Score uses mean pressure at the exact site. Plastic uses the log aperture
  of the existing [cylinder](../volumes/plastic_search.py) after restoring
  only permanent deformation. The common menu replaces the inherited
  proposal policy. All arms use the same paired Gumbel draws.
- Relational remembers average pressure relative to the leading parent by
  retained strengths, first edit improvement and first or second edit column.
  Both scalar memories use a multiplier of 2.8, matching the prior pressure
  substitute. Credits use design outcomes only.
- Associative adapts the [sequence learning rule](../volumes/recall_chain.py)
  to six abstract roles, parent rank crossed with edit position. A five-bit
  cue plus bias encodes which components each losing parent retained and
  whether the first edit helped. A residual update at rate .25 rehearses the
  three measured edits from best to worst. The first unit response feeds the
  learned successor matrix for the second proposal. This is a designed
  rehearsal order and a small associative model, separate from Frankenbolt's
  sensory tissue. No spontaneous invention is assumed.
- Combined adds log aperture, tradeoff credit and recall. Transfer substitutes
  the other school's credit and links, keeping local geometry. Scrambled rotates
  output rows by 1 through 5 positions across histories, preserving values and
  geometry. A separate control rotates the tradeoff readout. One-step repeats
  the first response. No-recall keeps only plasticity and tradeoffs.

Each history faces four new design worlds with 16 paired draws apiece.
All 512 panels per school share twelve unseen exam worlds. Memory designs
use full cues and oldest-sample omissions. Exams use full cues and omissions
at the other five positions. Motion tests ordinary and limited traction.
The two errors receive equal weight in mm/s². Counts across draws show
search variability. They are dependent measurements on shared worlds.

## Replay

From the repository root, run the last command alone to audit the saved run.
The first command regenerates the simulated tables and the second rewrites
the [frozen states](frozen.json), [panels](panels.jsonl.gz) and summary.

    $env:OPENBLAS_NUM_THREADS=1
    $env:MKL_NUM_THREADS=1
    python associative_worlds.py
    python -m pandora.associative_explorer
    python -m pandora.associative_audit

## Outcome

The prediction failed. Mean selected exam error after five and six trials,
then the best available single-world error in hindsight after six.

| Search | Motion 5 | Motion 6 | Best | Memory 5 | Memory 6 | Best |
|---|---:|---:|---:|---:|---:|---:|
| Random |14.136|13.504|12.194|19.600|18.979|18.111|
| Score |13.582|13.425|11.921|19.342|18.884|18.048|
| Plastic |13.624|13.425|12.016|19.374|18.931|18.073|
| Relational |13.689|13.469|12.122|19.280|18.810|17.975|
| Associative |13.938|13.477|12.179|19.537|19.018|18.134|
| Combined |13.484|13.434|11.992|19.349|18.917|18.032|
| Rotate links |13.513|13.415|11.997|19.378|18.919|18.026|
| Transfer |13.767|13.465|12.072|19.458|19.027|18.137|
| No recall |13.518|13.442|11.986|19.363|18.965|18.041|
| Repeat first |13.484|13.420|11.952|19.349|18.909|18.015|
| Rotate tradeoffs |13.810|13.536|12.139|19.421|18.959|18.125|

All arms started at 15.300 motion and 20.739 memory after four trials.
Combined beat score on 5/12 exams in each school. Its edge over score
at trial five on motion disappeared at six. Transferring foreign associations
and tradeoffs worsened both means. Rotating tradeoff addresses hurt on
12/12 motion and 10/12 memory worlds. A rotation can disrupt parent rank
and edit priors too. This leaves a simpler explanation worth testing by
holding those priors fixed and permuting just the retained-strength bits.

Combined chose an edited rejected parent in 159/512 movement and 318/512
memory panels. It selected a deliberately withheld pairing in 76 and 78,
respectively. Random selected 95 and 157. Recall did not establish a
novelty advantage. Both final proposals are sampled before either outcome
is used. The successor follows the internal response, not the sampled edit.

### A second thought that helped

Look up memory search seed 910211, design life 58203. The frequency-four
parent scored 27.259 against the leader's 18.377. Shortening that rejected
parent's window to two samples brought it to 15.090. The second association
offered this pairing in slot six and the judge accepted it. The repeated-first
control retained slot five. Mean exam error was 17.367 versus 18.363.
Relational alone found the same pairing.

Across all paired draws, comparing combined to repeated-first, the final
proposal changed 64 times on movement and 65 on memory. Compare the
chosen recipes averaged over all twelve exams per draw. Movement improved
9 times and worsened 9 times. Memory improved 13 times and worsened 13
times. The remaining 85 changes left mean performance unchanged. This
is a descriptive follow-up on shared lives.

Cold replay reproduced all 11,264 search records across 1,024 matched
panels. The audit independently recomputed the judge and exam scores.
The run measures search over [movement](motion.json) and [memory](memory.json)
tables. It makes no claim of improved driving or spontaneous reasoning.
