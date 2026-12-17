## 2026-12-17 20:42 - Can offspring develop their parents' discrimination without practice?

#230 prediction before running. #229 (dad0e8bc) transferred bud sites. Lookup offspring discrimination had no direct job. L140 and the Oppenheimer brief warn against crediting a strand without testing its receiver. Reuse bud_life.birth, opponent.inputs and bud_probes cold paired signs with Growing.pull. Test an isolated volume's native motor preference, not locomotion. No teacher or grade enters the field.

Chomsky asks for opposite cue specificity. Mozart wants novel equal-energy pairs. Cajal and Einstein want first responses with plasticity off at matched ages. Mendel asks for swaps at fixed dock seed. I expect parental exposure can bias the port but inheritance may lose direction. Use 16 founder families, identical twins exposed to synchronous P or opposed M drive, and a neutral N sibling with energy on one input only. Children grow with fresh irregular single-input drive, never paired. Test cold at birth, halfway and end. Require RMS pull to favor the experienced sign by (preferred-other)/(sum) above .05 on at least 3 of 4 novel paired trials. Require BOTH opposite parents to pass at end from identical beginnings and both corresponding full offspring to pass at end within a family. Neutral twins cannot supply both directions. Check generic readiness on neutral-parent and reset offspring. Look for transfer at fixed dock bends before attributing to strand. Record reverse selectivity separately. No switching criterion after seeing results.

### Second assay prediction

Phase test produced 0/16 opposite parent pairs. At 4052 all 160 mature offspring including resets favored P. Some other panels hit the 64-bud cap. No qualified parental phase capability. Lookup motor selectivity (L164, L208) suggests checking the port on a simpler distinction before inferring inheritance. Separately test input location. Keep the same scoring rule. Expect localized exposure to change which input evokes more pull. Use the first 8 blocks to reduce clipping. Parents hear only A or B. Neutral siblings and descendants get simultaneous irregular two-axis drive with independent signs, no isolated input. Evaluate on new isolated signals. Predeclare both enhanced and reverse (habituation-like) parent pairs separately and require child direction to match the corresponding parents.

### Follow-up prediction

Location reverse preference appeared in parent families 1,3,4,9,11 at 336 (zero based). Only family 1 at 4052 matched at 168, none at 336. Treat the early match as exploratory. Hold 4052 material fixed with three fresh neutral noise streams and new challenge draws. Also restore parent material 4050. Expect no reliable match. Test experienced siblings separately on isolated P and M development as a positive control for capacity. Retain the five original families as denominator.

### What transferred?

The phase panel tested a distinction the parents never reliably developed. P and M used the native two-channel opponent.inputs wave and its sign flip on channel two. N and all children received only one channel with irregular signs. At tick 672 zero parent pairs passed in either direction. On child material 4052 all 160 offspring, including resets, favored P. Bud limit blocked further sprouting in 16/48 parents, 141/160 children at 4051 and 7/160 at 4053. This test cannot establish transmission.

Location used P for exposure to the first port alone and M for the second alone. All neutral development stimulates both simultaneously with independently randomized signs. Per-tick squared input is matched across conditions. The common amplitude envelope remains, so withholding refers specifically to isolated stimulation. No reward, prediction of success, LLM or feedback from the evaluator. No bud limit reached here. Calls compare the RMS of native pull over 24 driven and 16 silent ticks from cold state. Each of four diagnostic pairs uses unfamiliar wave parameters. Each sign starts separately with writes disabled. The score is external. No classifier fit. Every newborn was silent.

At tick 168 family 9 favored familiar inputs. At 336 no parent pair favored familiar inputs and five pairs favored the other location (1, 3, 4, 9, 11). Thus either input history can change mature preference within a common founder. These are exposure effects, not evidence that avoiding or seeking a stimulus improves behavior. No neutral sibling can show both preferences, but a common bias can supply one side.

Children inherit only the final Unary strand and 0.2 times the two dock bends via bud_life.birth. First label selects strand, second bends. NN uses a neutral parent. Reset uses founder strand with zero bends. The five reverse pairs changed strand counts across P and M. At tick 336 none of their 15 paired comparisons matched. Only family 1 on material 4052 matched at 168. P offspring had negative contrasts on all four probes and M offspring positive. Crossing the two dock seeds kept that distinction, using a neutral seed lost it.

The follow-up produced zero final matches in 20 more neutral comparisons, including returning to material 4050. Family 1 never repeated its early match. Family 11 matched at 168 on 4052 with noise 7803, surviving fixed P or N bends but failing at fixed M bends. Fresh rearing changed noise and envelope together. Experienced controls on PP/MM produced reverse pairs in three other families (7,12,15) on 4050 and none on 4052. Even direct exposure did not restore the five original parent pairs in those controls. A general developmental or material mismatch remains possible. All comparisons reuse families, so do not treat them as independent trials.

### The transient response was repeatable on new probes

Replaying both selected midpoint states reproduced the original entire panel of motor measurements exactly. Eight new sets of four challenges each (94000 through 94007) kept both full pairs' reverse preferences in 8/8 sets each. Fixed P, M, N bends gave respectively 8, 8, 0 matches for family 1 and 8, 0, 8 for family 11. These sets test the same selected states. They add no independent inheritance trials. A transient first-exposure match is possible here. Stable reconstruction across rearing conditions remains unsupported. Next vary the neutral growth history alone at fixed material and envelope and test whether the same inherited difference reliably changes the direction of the motor signal. No body task, faster learning or benefit measured.

### Replay on CPU

Run the following modules in order from the worktree root. Compare stdout as parsed JSON to the linked records. Controls and midpoint replays read the committed earlier records. Ages in ticks. Family indices start at zero. RMS arrays use family, label, challenge and positive/negative condition. Bud counts and denied attempts flatten family then label.

- python -m pandora.inherited_skill gives [phase](../../pandora/results/growth/inherited-skill.json).
- python -m pandora.inherited_skill --location gives [location](../../pandora/results/growth/inherited-location.json).
- python -m pandora.inherited_control gives [fresh panels](../../pandora/results/growth/inherited-control.json).
- python -m pandora.inherited_midpoint gives [midpoint checks](../../pandora/results/growth/inherited-midpoint.json). Matching flags are full pair, fixed P, fixed M, fixed N.
- python -m pandora.inherited_skill_report summarizes the first three. Four development tests passed with python -m unittest pandora.test_somatic_buds.

Source conditions are founder rows 0 through 15, seed 2124, material 4050 for parents, 4051 through 4053 for offspring, growth dose .1, native threshold 1. Neutral histories are shared across families within each panel. The isolated live field supplies the motor signal. A supplied developmental schedule replaces body interaction. This is a lead for independent verification.
