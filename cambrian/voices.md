# First readings

Independent fresh contexts A–O, same model. Selected original passages before translation. Links from the readers motivate mechanisms, not our predictions. Examples and proposed tests are the readers' own.

**A · Logistics** [Inventory](https://learn.microsoft.com/en-us/dynamics365/finance/general-ledger/inventory-posting-profiles)

> Reserve makes a promise visible before anything moves. Given an order ID and quantity, keep stock on hand and a ledger of active claims. In one indivisible step, accept a new claim only if enough stock remains free. Return a receipt or refusal. Dispatch subtracts the claim from both stock and ledger. Cancellation removes only the claim.

**B · Projects** [Kanban](https://kanbanguides.org/wp-content/uploads/2020/07/Kanban-Guide-2020-07.pdf#page=6)

> Given a ready task and a ledger of free and occupied slots, atomically assign one free slot to that task and return a permit, or return “wait.” Completion or cancellation frees the slot. This preserves ownership and total capacity while discarding differences in effort per task.

**C · Collective decisions** [Seeley et al.](https://pubmed.ncbi.nlm.nih.gov/22157081/)

> A scout backing A encounters a dancer advertising B. Each holds a site identity and an activity state. If identities differ, a stop signal can end B’s dance, freeing attention for other proposals. This preserves the distinction between alternatives while discarding the reasons behind each preference.

**D · Economics** [Hayek](https://www.econlib.org/library/Essays/hykKnw.html)

> Each round, read requests and capacity. Store one price per resource. Raise it proportionally to excess requests, lower it for spare capacity, and broadcast it. This preserves accumulated pressure while losing requester identities and causes. Local substitution connects markets.

**E · Communication** [Clark & Wilkes-Gibbs](https://web.stanford.edu/~clark/1980s/Clark.Wilkes-Gibbs.86.pdf)

> Keep a tentative label–target pairing. On mismatch, revise it. On acceptance, release the next action and save the pairing for reuse. Translation can preserve the target while losing the original imagery.

**F · Archives** [ISAD(G)](https://www.ica.org/app/uploads/2024/01/CBPS_2000_Guidelines_ISADG_Second-edition_EN.pdf#page=12)

> Given a file ID and stored parent links, follow each link, accumulating relevant descriptions until the responsible office is known. Pass that office to the dispatcher. This preserves provenance but misses informal collaborations across branches.

**G · Teaching** [Wood et al.](https://sachafund.wordpress.com/wp-content/uploads/2018/10/wood_et_al-1976-journal_of_child_psychology_and_psychiatry.pdf)

> Given an attempt and cue history, store one bit per step. Set it after unaided success on a fresh example, clear it after unaided failure, leave it unchanged after help. Output which step to probe next. This preserves independence while losing error detail.

**H · Inquiry** [Platt](https://courses.cs.duke.edu/fall04/cps296.2/science_platt.html)

> Given candidate tests and a table of rival predictions, group rivals by predicted outcome for each test. Return the cheapest test that separates them. This preserves observable distinctions and loses differences in reasoning. Feed surviving rivals into the next round.

**I · Institutions** [Article I §7](https://www.archives.gov/founding-docs/constitution-transcript)

> Given a bill and objections, append their pairing to the journal. Retrieve the pair for reconsideration and forward it together if the first vote succeeds. This preserves stated reasons while losing private motives.

**J · Self-organization** [Olfati-Saber and Murray](https://www.ee.iitb.ac.in/~dc/EE749/Olfati.pdf)

> Each neighbor stores an activity rate. Read both rates a,b, compute d=(b-a)/2, then output and retain a+d,b-d. This preserves total activity and erases the pair’s difference. Cycle through the edges of a connected network and everyone approaches the mean without counting participants.

**K · Geometry** [Vicsek et al.](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.75.1226)

> Each tick, add neighboring unit heading vectors to a zeroed running sum and count them. Output the sum’s direction and its length divided by count as agreement. At zero agreement, hold course. Disjoint groups can merge sums and counts exactly. Individual identities and spatial patterns disappear.

**L · Algebra** [Shapiro et al.](https://perso.lip6.fr/Marc.Shapiro/papers/2011/Comprehensive-CRDTs-RR7506-2011-01.pdf#page=16)

> Index each observer’s cumulative reports by identity, merge by keeping the maximum per observer, then sum to trigger action. The overlooked step is retaining identity until after merging. Reports (2,0) and (0,2) both total two. Merge each with (2,0) and one stays at two while the other reaches four.

**M · Distributed systems** [Lamport](https://lamport.azurewebsites.net/pubs/time-clocks.pdf)

> Increment on local events and attach it to outgoing messages. On receipt, store and emit max(local, incoming) + 1. A compiler worker at 3 receiving a build result stamped 8 records 9. Relays preserve causal order across arbitrarily long chains without synchronized clocks. A downstream stamp ≤8 would falsify that guarantee.

**N · Design** [Clark & Wilkes-Gibbs](https://www.sciencedirect.com/science/article/pii/0010027786900107)

> Given a proposed label and a partner’s visible choice, keep the label provisional until the choice matches. Then store the pairing for that partner and output a reusable cue. A mismatch prompts another description. This preserves joint reference while shedding descriptive detail.

**O · Cognition** [Kahneman et al.](https://www.sciencedirect.com/science/article/pii/001002859290007O)

> Watch two identical cups after someone hides a coin under one. Store a pointer to that cup. Update its position from successive sightings, then pass the current location to the reaching hand. This preserves ownership while discarding the path. Only one cup needs tracking.
