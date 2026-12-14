# What must a prompt preserve?

[Experiment 155](../../log/2026-12-14/0252-which-distinctions-must-survive-a-prompt-join.md) · [Executable audit](retention.py) · [Measurements and witnesses](retention.json) · [Original school](README.md)

**Define an operation by what its successors must be able to observe and change.** A list of distinctions is enough to tell whether some decoder exists on a finite set. For an actual replacement, also specify which answer means what, how to decode it, what may be edited and the cost of doing so.

## A case to try

The same model read the same assignments in two orders. Each query started fresh in the first two columns. In the last column the question about A came after printing B and inserting its actual reply.

| Assignment order | A alone | B alone | A after B |
|---|---:|---:|---:|
| A=0 C=1 B=0 | 0 | 0 | 0 |
| B=0 C=1 A=0 | 0 | 0 | 1 |

Both isolated readings are right. Even keeping both intact cannot recover the behavior of this reader in conversation. The late target here is **what the reader would do**, including errors. The world still says A=0. Distinguish behavioral fidelity from factual accuracy.

From the root run the following. Swap 021 and 120 to see the two histories. Look at u in the reversed program.

~~~powershell
python -m agent_shelf.prompt_ops 001 --names abc --order 021
python -m agent_shelf.prompt_ops 001 --names abc --order 120
python -m agent_shelf.prompt_ops.retention
python -m unittest agent_shelf.prompt_ops.test_retention agent_shelf.prompt_ops.test_school
~~~

## A small contract for the next builder

Let x be a complete case. Define F(x) as the tuple of answers to **every allowed continuation**. A message m is sufficient exactly when m(x)=m(y) implies F(x)=F(y). Necessity follows because one input cannot make a fixed decoder return two answers. For sufficiency, store the common answer tuple under each message. The function contract in retention.py constructs this decoder or returns the first incompatible rows. With K distinct tuples the minimum fixed-width size is ceil(log2 K) bits, assuming a known codebook and no side channel. The encoder must actually be able to compute the tuple. This bound supplies neither free observations nor transfer to unseen cases.

With two reported bits u,v, all 256 deterministic maps into four messages were enumerated. 84 allow reconstruction of their difference. Only 24 still work if we may also set u to zero and ask again. The second answer is v, so together the questions recover u as well. This is exactly the reversible set. Agreement alone merges 00 and 11. After the reset they demand 0 and 1.

Of the 24, eight directly expose the difference on a specified output lane somewhere without inversion. Eight allow either logical bit to be flipped by toggling one fixed physical lane per bit. The sets are disjoint. A flip of either input must change the difference lane, so both edits would have to toggle the same lane and become indistinguishable. For (u,d) with d=u XOR v, changing u physically alone changes both decoded values. Toggle both lanes to implement the logical u flip. Reset u by writing (0,u XOR d). The interpreted edits were checked on all four pairs. This is the [nuclear relations](../../volumes/RELATIONS.md) cut applied to a message.

On the [first shelf](machine.py), ask for u, v, their difference, v after u, and u after v. The resulting menus require 12, 7 and 6 distinct messages on ABC, colours and review respectively, or 4, 3 and 3 bits. Each vocabulary contains a collision even with all truth values fixed. From u,v alone the best possible tables for the two history questions scored 30/34, 31/44 and 38/39 correct respectively out of 48 per question. These are replay bounds with context hidden. Access to the ordered transcript changes the contract.

## Did composition add a capability?

Each group is eight worlds in six orders from #149. The two readers are independent contexts of one frozen SmolLM2-135M with a forced digit readout. The test target is true first-versus-second disagreement. We froze XOR before scoring. For comparison we gave each individual one-bit output its best possible decoder in hindsight, including constants and inversion. We also enumerated all decoders of the original pair. None see names, order, confidence or source facts at decode time.

| Correct /48 | ABC | Colours | Review |
|---|---:|---:|---:|
| Best single original bit |25|27|27|
| Best possible original pair |25|27|27|
| Original pair plus XOR |24|27|25|
| Best single target-last bit |30|30|27|
| Target-last pair plus XOR |39|30|21|
| Original pair retained plus separate target-last verdict |39|30|21|
| Original pair retained plus duplicate original verdict |24|27|25|

The original two bits offer no truth gain over the best individual bit under this score. With each target moved last in its own copy, ABC beats both new individual bits and retains both **placed** answers through the reversible encoding. Replacing the original readers this way changes 29, 9 and 14 original pairs. On ABC it loses 2 previously correct first answers and 7 previously correct second answers despite better aggregate retrieval. The stronger preservation claim fails.

The separate path keeps every original answer on all 144 rows. It improves on the original pair ceiling twice and beats even the strongest individual placed bit on ABC alone. The extra path uses two more measurements (four logical prompts, 96 input tokens vs two and 48). Repeating the originals at equal cost adds nothing. The benefit comes from observing changed contexts. Sending raw originals plus the extra verdict needs three wires. Exact vocabulary-specific compression of these triples needs 8, 5 and 4 codes. The review triples are 000, 001, 101, 111. The unused original pair 01 makes room to split 00. This saves a bit only on observed support with a shared codebook. Even a perfectly preserved extra answer can be unhelpful.

For each of three [frozen branch selectors](../../transformer_shelf/radial.py), seeds 11, 29 and 47, conditional selection between v and its wired complement gave exact round trips and matched the extra verdict on all 144 cases. This is an interface check, with no neural learning in this replay. The archived Smol prompts supply the readings. The wiring and selector compute the relation.

## Applying the same test to a research role

A Reviewer who only says “agree” can serve a stop decision. If a later reviewer may retract the claim, retain the evidence reading too. If they may ask what an adviser would have said after seeing a different report, preserve the relevant history or a demonstrated sufficient substitute. This is a proposed handoff rule, untested on open research. No production changes.

For any proposed join record the old observable ports, new question, allowed interventions, accessible memory, decoder and budget. Require a witness against a cheaper message, a measured receiver and an audit of every previously correct answer. The next open test is whether one selectively requested extra observation can preserve the gain on unfamiliar names.
