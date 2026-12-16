# Atlas of distinctions

Read [the original field notes](voices.md) first. Fifteen fresh same-model contexts, one per territory, each asked for a compact toolbox, an overlooked operation, state, loss, example, failure and source. These are conceptual consultations with source leads, not a systematic review or interviews with practitioners. Natural cases stay abstract. The two grounding accounts share a study. The direct [inventory definitions](https://learn.microsoft.com/en-us/dynamics365/supply-chain/inventory/inventory-on-hand-list) distinguish physical and available stock. The specific receipt protocol is our adaptation. Likewise the price update is a toy suggested by the reader, independent of Hayek's historical example.

The common description is a transition with named inputs and outputs, a clock, the distinctions retained in state and a next operation that could expose loss. In diagrams a fork copies a value. Forking the machine can create two owners. The difference matters here.

~~~text
observations → align by key → union → total → sign → direction
requests → shared claim → ticket → finish → availability next tick
alternatives → predicted replies → choose → observe → survivors ↺
~~~

## Crossings with evidence

| Fields and status | Shared operation and what travels | Where it breaks and what restores it |
|---|---|---|
| A logistics × B projects · same with adapter | Unit of stock ↔ bench slot. Accept reduces free count, cancellation restores it. A receipt ↔ a permit. | Finishing consumes one and releases the other. Preserve disposition and empty state. A count alone cannot release by owner. |
| B × M distributed processing · restricted | A serial orders grants as a clock orders local events. Attach it to a request and compare later. | A newer event need not belong to this claim. Check equality and actor. Even equality fails across reset. A full logical clock and a claim check are different operations. |
| K geometry × L algebra · composition | A mover ↔ a writer slot. Merge compatible entries before reading a total. A routing duplicate has no effect. | Signed votes are not monotone counters. Max of −1 and absence 0 loses the voter. Use explicit presence and immutable values. Changing values need version semantics. |
| K × C collective choice · restricted | A positive heading ↔ a vote. Combine margins and take a sign. | A group decision erases its margin. Preserve signed sums on disjoint groups, plus keyed contributions on overlap. This tests voting, leaving selective interruption untested. |
| D economics × A allocation · superficial as a guarantee | Price and a permit can both steer requests away from scarcity. | Price carries pressure, a permit carries exclusion. Synchronized clients leave a slot idle. Separate routing by identity and keep a shared grant. |
| G education × H discovery · same with adapter | A misconception ↔ a candidate rule. A lesson ↔ a query. Partition candidates by predicted response, retain the observed class. | A tutor-supplied answer need not identify the student. Require unaided trials or model assistance. Tested on exact rule identification only. |
| H × N design × M compilation · composition | A defect becomes a design constraint. Search possible panels for distinct observable effects of candidate programs. | Changing the tested family may erase the separation. Keep candidate IDs and rerun their actual outputs. Panel 254 is specific to these programs. |
| O attention × I institutional memory × F archives · restricted | Fact to object, objection to decision, description to record. Hold a stable pointer through a change in location or wording. | The receipt trial tests rebinding only. A filing hierarchy can supply context by inheritance, while a moving cup needs tracking and an objection can have several targets. Preserve relation type, version and multiplicity. |

## Proposed and unresolved

| Field lead | Smallest operation to try next | Distinguishing intervention |
|---|---|---|
| E language × N improvisation | Store partner, cue and target after seeing an agreeing choice. Reuse the cue instead of the full description. | Swap one partner's layout. Continued progress with incompatible choices would disqualify progress as proof of agreement. |
| J regulation × K scaling | Replace two neighbors by their mean together. On equal masses this preserves total and loses difference. | One-sided updates can converge to a different total. For unequal group sizes carry mass and sum. Spatial convergence remains untested. |
| F archives × E translation | Traverse parent links from stable IDs to the first responsible scope. Cache a name only within that scope. | Swap parents of two “Repairs” records. Equal strings must route differently. Add cross-links for joint ownership. |
| C leadership × O inhibition | Interrupt an activity conditional on incompatible proposal identity. Keep a pending proposal, forget the argument. | Shuffle targets at equal interruption count. If time and deadlock rate hold, targeted interruption has no demonstrated value. |
| G development × I accountability | Keep an independent-success bit per skill, unchanged on help. | Hide who supplied the answer. Compare independent success next time. A bit cannot record recurring error type. |
| M clocks × H inference | Stamp an event after all received dependencies. | Two equal histories of scalar stamps can hide unrelated actions. Retain dependency edges for causal queries. |

## What came from the lab

The working checkout's nuclear relation crossing example distinguishes circuits by intervening at a hidden join. Shelf diagrams distinguish copies of a sample from delayed samples. The grammar research grows legal trees from signatures and gives each occurrence private state. Here the join under intervention is a projection, and making copies of a grant circuit changes capacity. The [genome language](../volumes/GENOME_LANGUAGE.md) distinguishes copying a circuit from preserving its interpretation. The [shelf index](../volumes/shelves.py) separates supplier from function. The [text board](../agent_shelf/investigate.board) carries evidence into a check. The [school guide](../SCHOOLS.md) supplies the equal-summary, different-next-event test.

We kept the existing compiler's scalar, flag and delayed links. R is a fixed bundle of scalar wires in a front end. No new runtime primitive earned a place. A distinction absent from scalar types is whether two rows have compatible key spaces. The compiler accepts same-width reports from unrelated namespaces. Aligning those keys, selecting the right clock, recognizing sources and inventing candidate explanations remain outside the genome.

The best current higher-order part is **merge before projection with a declared unit**. It is useful when duplicate delivery must be invisible. In a count of visits, deliberate deduplication by visitor would erase the behavior of interest. That refusal to generalize is part of the interface.
