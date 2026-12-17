## 2026-12-17 20:23 - Phenotype pressure on genome arithmetic

#227. Owner clarified direction as phenotype putting pressure on genome. Predict that one connected bud changes tip charge and eventually the written strand compared with the same bud disconnected. Identical write histories despite charge differences would restrict the effect to subthreshold pressure. Compare two starting bend patterns too. Intervenability and lookup L140 suggest round-tripping the strand through Unary. Reuse 2012 Council sham and cut on the same baseline. The earlier comparison disabled genome writes. Here allow native writes throughout, stop further buds after the first to isolate it. Measure the strand alone, apart from the separate dock seed in bud_life.inherit.

### The same addition came three ticks later

Run python -m pandora.phenotype_pressure from the repository root. See [events](../../pandora/results/growth/pressure.json). Reuse seed 2124, repeat waveform, .1 dose and founder [4,4] from #225. Each of two starting bends from births crosses both force ports. Twins fork after first birth. Disable later sprouting in all three. Sham refreshes connectivity. Cut moves the new pair onto unused endpoints, also changing the original node degrees. All 1024 ticks run in the offline live volume without hive or body feedback. These four related comparisons share one founder.

|Bend and port|Birth|First charge difference|First length difference|Connected final|Isolated final|
|---|---:|---:|---:|---|---|
|0 A|40|41|76|15,14|15,15|
|0 B|55|56|105|14,16|15,16|
|1 A|32|34|43|15,15|15,15|
|1 B|45|46|70|15,16|15,16|

The sham matched every tick. In 0 A both reached [6,6] on tick 43. The isolated twin added its next left dot on 76, connected on 79. In 1 A and B the timing differences disappeared from final counts. Use the event history when comparing inheritance. Writes are [tick,left,right]. Field deltas record the first differing tick and maximum absolute difference, with tips measured as site indices.

Growing.learn supplies the arithmetic. Each strand tip accumulates signed local load. At absolute charge one it adds one dot and clears charge. Pool.refold follows nearby bends, so tissue can change both load and which site the tip samples. This is a supplied write rule. The experiment changes connectivity only within each pair. It shows a route back from anatomy to the strand, without identifying which route component matters most. All final strands round-tripped through Mendel. No offspring tested, no adaptive benefit established. Next cross the two 0 A strands with the same dock seed at rebirth and compare with swapping only the seed.
