## 2026-12-13 20:22 — Can the genome organize its own chromosomes?

#93 genome-chromosomes. Owner asks for genetics, information science and a mathematical bridge. Computational model only. #87 showed a reader can fit one tissue and fail on another. #89 cautions that dependence alone need not help. #92 evolved food and predator roles in either physical slot. Here inherit and select the recombination map in an outer population. Keep the #92 parents frozen to ask what gene order alone does. Every candidate map is shared by both parents in a cross. No mixing different karyotypes or changing copy number.

Before running. Six sexual #92 independent-tissue winners for selection and the six clonal winners for testing, 15 pairs each. Hold out parents and worlds, not the two ancestral families. From one random chromosome per seed 11,29,47 mutate moves, segment inversions, splits and joins up to three chromosomes. Two slots each with eight instruction groups (bud, copy, dock, fire, chemical receptor, signed gain, two read times together, two motor angles together). Preserve named addresses and all 16 groups once. Selection sees mean offspring meals in safety plus pursuit meals plus four per survival. No direct reward for linkage, chromosome number or retaining receptors. Enumerate all crossover outcomes with equal probability within each map, including reciprocal siblings. Compare expected values per offspring, never count siblings as independent evidence.

Genetics adviser expects within-organ linkage but warns about copying. Information adviser asks for ancestry information and hidden copies under slot swaps. Project adviser predicts opposite role order makes the two receptors important across organs. After exchange use shuffled maps with identical chromosome lengths and cut assignments, same order joined, original whole branches, grouped and intact parents. Compare genuine recombinant children with matched receptor labels and ancestry counts after scrambling other differing loci. The mathematician derived an exact falsifier. With C chromosomes, B=16−C possible internal cuts. Two genes d boundaries apart on one chromosome have mismatch p=d/B. On different chromosomes p=1/2 by independent parental orientation. For opposite parental roles p predicts loss of a cue, for aligned roles loss is zero. Origin information is 1−H₂(p) bits. Anticorrelation also carries information, so check the sign. Count a copy under either branch ordering.

Prediction: at least two selected maps beat length-matched random order on new pairs and reduce receptor mismatch below 1/2. Expect protection beyond receptor identity if offspring with both senses beat matched scrambles on genuine recombinants. Reject a benefit of extra chromosomes if joining their boundaries ties or improves performance. No claim of superiority to intact parents unless they are beaten. Treasurer funds 8–12 minutes locally, one frozen comparison. Stop after the held-out evaluation.

Frozen before opening held-out crosses. All three winning orders have one chromosome. Each search had a two-chromosome leader early. Seeds 11 and 29 placed 13,12,5,4 together and 47 placed 13,12,4,5 together (gain and receptor on each branch). Training score rose from 15.61,18.05,14.48 to 30.58,30.74,31.15 across four worlds. For one chromosome joining is identity, so also try forced midpoint fission. Additional diagnostic: keep receptors at their selected positions and swap the two gains with their respective branch's bud genes. Expect a loss on role-reversed crosses. Compare with six full random orders per seed. For conditional shuffles sample four permutations per reciprocal pair, hold differing contribution counts and receptors, exclude copies and check distances including branch swaps. Fresh worlds 930099, 16 plus their reflections.

Post hoc diagnostic approved by Treasurer. After seeing the selected cluster and the cue-matched result, preserve both receptors and both gains, shuffle only remaining informative sites within the same crosses. Expect residual loss because #87 timing mattered. Exploratory only. No new selection, parents or scenes.

### The four neighbouring instructions

[Map search and live replay](../../volumes/chromosomes.cjs) · [Frozen maps](../../volumes/results/chromosome_freeze.json) · [Every test cross and information matrix](../../volumes/results/chromosome_check.json) · [Cluster control](../../volumes/results/chromosome_cluster.json)

Three search seeds, 28 rounds of 18 mutants with five survivors per search. Every trial crossed all 15 pairs of six parents. Test used 15 new pairs from six other descendants, 16 new scenes and their vertical reflections. Each one-chromosome map gives 15 cuts × two reciprocal outcomes, hence 14,400 chase episodes and the same number of predator-free episodes per map. Offspring grow their own tissue and move in response to changing scent. Values average within map then across three searches. Each shuffle comparison averages six orderings per map. Different chromosome counts use exact probability weights, not equal absolute numbers of enumerated outcomes. Chromosome choice never influenced fitness except through offspring.

| Inheritance | Survived and ate | Mean combined score |
|---|---:|---:|
| Unchanged parents | 80.7% | 11.45 |
| Selected orders | 48.4% | 8.44 |
| Whole branches exchanged as in #92 | 38.2% | 8.55 |
| Selected orders split at midpoint | 38.6% | 7.57 |
| Selected orders with gain and bud positions exchanged | 29.6% | 6.95 |
| Branches contiguous in listed instruction order | 28.6% | 7.02 |
| Length-matched shuffled order | 21.4% | 4.66 |

The three selected scores beat the mean shuffled score for 15, 15 and 14 of 15 parent pairs. Combined score per world includes safe meals, meals before capture and 4 for survival. Whole-branch exchange slightly leads on that score. It trails on simultaneous feeding and survival. Parents lead both. Extra chromosomes had no demonstrated advantage. The mandatory cut, small panel and fixed developmental groups constrain this conclusion. Whole-branch exchange is one specific cut, not the distribution used in the map search.

| Search | Neighbourhood in order, A and B denote physical slots | Opposite-role cue loss | Within / across slot origin information, bits |
|---|---|---:|---:|
| 11 | gain B, receptor B, gain A, receptor A | 2/15 | .344 / .150 |
| 29 | gain B, receptor B, gain A, receptor A | 2/15 | .336 / .155 |
| 47 | gain B, receptor B, receptor A, gain A | 1/15 | .381 / .120 |

For all maps checked, exact enumeration agreed with the mathematician's formula for every locus pair. Eight of the fifteen held-out pairs had opposite roles. Retention of both receptor types averaged 94.1% over all pairs. Within-slot information was higher on average among loci where parents differed, despite the cross-slot cluster. The calculation measures shared ancestry, not sensory meaning.

Information control. Reciprocal assignments on informative loci preserve parental counts. Keep both receptors, discard copies under either permutation and require equal distance to the nearest parent. On 1584, 1608 and 1680 matched assignments including repeats from four randomizations per cut, surviving with food fell from 48.0/49.6/50.8% to 22.8/25.5/23.1% after scrambling. In the exploratory control holding both gains too, matched intact 48.0/49.6/50.8% versus scrambled 31.0/32.5/37.5% (1584/1608/1678 assignments). Gene order protects more than receptor labels. This does not isolate a causal gene pair. Swapping gains with bud positions changes both. Both genetics and information advisers cautioned against inferring that the cluster alone explains the benefit.

Odd sibling. With map 47 and parents 11-1 and 11-2, cutting after position 14 splits the two receptors. One child has food twice and the other danger twice. Cutting after 13 gives both receptor types to each child, yet the second survives 32/32 and eats zero meals. Receptor inheritance alone cannot certify function. Reproduce with unused result names.

~~~sh
node volumes/chromosomes.cjs select maps.json
node volumes/chromosomes.cjs check maps.json check.json
node volumes/chromosomes.cjs cluster maps.json cluster.json
node volumes/chromosomes.cjs watch maps.json
~~~

Manager decision. Keep the matched recombination test and stop. Next isolate timing versus motor strength by moving just one source at fixed receptor identity. The chromosome layout was inherited in the map search, while the foragers supplied a frozen parent panel. Evolving maps and foragers together remains open. Three independent maps do not establish a general law about natural chromosomes.

About six minutes including genetics, information science, project and mathematics AI advisers plus Treasurer. The Treasurer supported the fixed-cluster diagnostic instead of another search. All three files reproduced byte for byte. Guarded the #92 CLI on import and verified its original replay. Local CPU only. No aggregate token meter, no evidence batches or credit. Outstanding cached 2,614,784, uncached 38,057, output 12,612 tokens, none cleared.
