# Who follows after hunger clears?

Run from the repository root with Python and NumPy. [The saved circuit](pair/circuit.json) is a verified 85-step schedule. The first command loads it and the frozen seed 11 cue detector.

~~~powershell
python -m language_shelf.play
python -m language_shelf.play --first "The light is followed by the beetle unless it is hungry." --bits 011 100 000
python -m language_shelf.play --second "The beetle follows the moth." --bits 000
python -m language_shelf.clause "The beetle no longer follows the light."
~~~

Each digit means hungry (1) or fed (0), in beetle, light, moth order. Light hunger is a synthetic control. Only the first tick of play contains words. Change the middle bit of 100. Nothing happens. Change the first bit and both links can become active. The last play example keeps two active links but breaks the path. The separate clause command starts with prior following and uses the handwritten cue reference.

A path means two active edges with one shared participant in the right roles. It never asserts that the beetle directly follows the moth. The two child records stay queryable. [Chain evidence](chain.json) covers all 36 × 36 ordered sentence pairs with staggered writes, then eight hunger settings each. Seed 11 passed 10,368/10,368 joint checks of roles, a late identity per child, snapshots, activity and path. 864 had a path. This is exhaustive for that script. It does not test arbitrary discourse.

## The smallest distinction we found

After “The beetle follows the light”, try either “The beetle no longer follows the light” or “The beetle follows the light unless it is hungry” with a hungry beetle. Both yield zero pursuit. Clear hunger with no new words. Only the exception resumes. A one-bit report of current pursuit loses that distinction.

[Compiler refinement](../volumes/memory_classes.py) groups reachable states when **every** future string of allowed inputs gives the same observed outputs. [Measured table](check_full.json) uses three fixed positions, all 36 forms at write, then either role query under any hunger on blank ticks. Writes may recur. These are counts of distinguishable states for a specified reader, including cold start.

| Allowed writes | Input rows | Reachable | Future active bit | Valid and queried identity | All outputs |
|---|---:|---:|---:|---:|---:|
| Everyone hungry | 52 | 31 | 5 | 7 | 31 |
| Every hunger pattern | 304 | 43 | 5 | 7 | 43 |

Five means always off, always on, or dependent on one of three hunger sources. Seven means empty or one of six ordered pairs. Either task alone needs at least three fixed binary memory bits. Preserving all outputs crosses from five bits to six when we allow fed writes. Those are lower bounds under these input alphabets, without rereading or other memory. They do not measure entropy of a trained network or neural criticality. The twelve extra states let each guarded pair remember an active write even when the current decision changes. Present action cannot reconstruct that past. No proof of a universal linguistic primitive follows.

## Builder's port card

[Clause](clause.py) generates an ordinary volumes descriptor. Use grow()["modules"] to import the modules together. Pass the descriptor to volumes.engine.Compiler and use Runner.from_program on the built schedule. One step per world tick. Start a new runner for a new scene. Call Scene(detector=load()) with load from [school](school.py) for the frozen adapter. Scene() uses the reference tags. Inputs marked S are exact scalar integers and F are flags. The compiler checks scalar versus flag. The adapter owns the narrower ranges and role names.

| Part | In | Out and timing |
|---|---|---|
| orient | first,last S distinct IDs 0..2, passive F | actor,target S immediately. A single exchange for passive voice, implemented by two selects |
| store | write F, data S | value S now on write, otherwise previous value via one tick feedback, initial 0 |
| read | index S 0..2, x,y,z S | selected value S this tick |
| clause | write,passive,askTarget F, first,last S, guard,stop mutually exclusive 0/1 S, h0..2 independent hunger 0/1 S, p0..2 signed positions S | valid, actor,target, guard,stopped, suspended, supported, thenActive, active, who,where all S. Ignore IDs and positions before valid. askTarget false asks for actor. Snapshot taken on write. supported reports whether a stop immediately followed activity of the same ordered pair |
| chain | c0_, c1_ prefixed clause ports except shared hunger and positions | prefixed child outputs plus path S. Joins target to next actor by equality, gated by both activities |

[Development](chain.py) repeats the clause bud and adds a local join per neighbour. [Genome](pair/genome.json) supplies only copy count. The recipe and direction are handwritten. This reuses the [genome node, delay and archive format](../volumes/genome.py), with a new growth rule. Two copies were evaluated. No automatic discovery of grammar, unbounded recursion, colony genome writing or selection for frequency was tested.

## What supplies each capability?

| Linguistic question | Existing computation and boundary |
|---|---|
| Morphology and voice | The new 3-output linear school reads binary word presence plus bias. Four sentences teach unmodified, passive, guarded and stopped contrasts. No inflection generator. Noun order comes from the adapter. |
| Syntax, agency and dependency | The oriented join preserves the ordered pair across passive paraphrase. Reversal exchanges the IDs. The meaning of follower is supplied. This is a role permutation, with no spatial seam needed. |
| Semantics, reference and deixis | A stored ID addresses changing hunger or position. The [hive reader](../agent_shelf/information/volume_reader.py) is precedent for indexed recall. [Graft work](https://github.com/trbremm/creepy-crawlers/blob/221a606240a43d947ec0421eef4fb8bf6b2f81d6/log/2026-12-14/0134-semantic-addresses-for-insulated-grafts.md) motivates changing the address separately from the value. No learned pronoun resolution. [A turning cell](../volumes/genome_orient.py) offers a future frame change for here/there. |
| Time, negation and pragmatics | A delayed register plus match on both IDs tests immediate prior activity. Stop suppresses pursuit persistently even when unsupported. Unless suspends a directive, leaving what actually happens open. Neither general negation nor a pragmatic inference engine. |
| Agreement, possession and causality | Equality tests a shared identity at the join. Feature agreement could use that test on number. Possession needs a distinct relation and transfer rules. Hunger interventions test circuit dependence. None of these establishes understanding of causal language. |
| Composition, recursion and interference | Bounded repetition preserves child ports. A new write overwrites one slot, independent copies avoid this loss. [Hive dialects](https://github.com/trbremm/creepy-crawlers/blob/d271a5732a40ec65783a36160c19bcfba3b0f3c5/transformer_shelf/dialect.py) and [crawler edits](https://github.com/trbremm/creepy-crawlers/blob/f1bbf7b4ff1edfe29da974961b88401351e0b212/agent_shelf/information/reread140/README.md) motivate testing future operations after compression. Sandbox review (local experiment 130) motivates retaining a donor until a new lesson adds a distinction. |

### Learned versus supplied

The handwritten recognizer restricts the forms to “the X follows the Y”, “the Y is followed by the X”, their “no longer” variants or an optional “unless it is hungry” on an unstopped clause. It supplies entity boundaries, ID mapping, validity and the convention that “it” means actor. The detector sees the whole accepted token set minus articles and names. Frozen weights and a positive-logit threshold alone supply the three tags in play, chain and live. The handwritten tags are used to teach, certify and compare. Unsupported sentences are rejected. Reordering the same words would fool a bag if the recognizer were removed.

[School results](school_full.json) use 500 full-batch logistic updates, rate 0.5, starts [11](tags11.json), [29](tags29.json), [47](tags47.json), no selection. Each got 4/4 training, 20/20 remaining single forms and 12/12 withheld passive combinations. The last group gave 768/768 correct joint role, tag and then/now results per seed. The 12 forms reduce to two new feature vectors. All names are removed before learning. These correlated checks cannot establish general English transfer.

[Binary switch](switch.py) compares conventional choice, masked attention, and the same frozen radial selector evaluated directly and through the transformer shelf. [All eight binary triples](switch.json) agreed for all three frozen seeds at placement 106, density 1. This isolated comparison does not deploy a transformer in the clause. Geometry supplies radial mixing in those checkpoints and oriented eyes in the bug. The running clause uses exact scalar select. No new volume training was needed.

### Live grounding

[Six runs](live.json) use [bug 2222](../bug/bug.py), four segments, reset 11, 240 physics steps each. The beetle is represented by the millipede simulator. Its learned movement changes the next eye input. A handwritten adapter grants the beetle visual access to the named stationary target only while its pursuit is active. The light and moth have no motors. Reversing roles suppresses beetle pursuit. Hunger is externally set. The body keeps walking and searching in darkness.

At tick 40 replace following with a pause or stop. Both yield dark eyes. At tick 100 clear hunger. At the same head position the resumed eyes read 0.540 and 0.625 versus zero and zero. By tick 160 the two distances to light are 0.08 and 0.40 m. By tick 240 they are 2.95 and 2.85 m. Final distance would favour the stopped animal. This tests coupling and exposes a poor behavioral score. It does not demonstrate sustained tracking.

## Replay and next gap

~~~powershell
python -m language_shelf.play --build
python -m language_shelf.check
python -m language_shelf.school
python -m language_shelf.chain
python -m language_shelf.switch
python -m language_shelf.live
~~~

The last two require CPU PyTorch and local shelf weights. Build verifies the stored descriptor and circuit. School checks reproducibility against the saved weights. The three partial text files preserve early console captures truncated by the output pipeline. Use the complete JSON replays above.

**Next test — which episode does “no longer” refer to?** [Failure trace](chain.json) ends with supported=0 after following, a hungry suspension and a stop. A cold stop also gives zero. Ask for the last actual activation of this ordered pair. Compare a one-tick register, a global ever-active bit and a pair-addressed trace. Insert a distractor with the same actor but a different target, then swap only the requested target. Decide what can be recovered before training a reader. Keep the question of what counts as an interrupted episode separate from the ability to retrieve it.

## Which stop counts?

Try this experimental reader from the repository root.

~~~sh
python -m language_shelf.stop_repair FSGHS FSFHS FSH GHAS FSGH
~~~

Each letter is one tick. F means follow the light. G adds “unless hungry”.
M follows the moth. S stops following the light. H and A say nothing and
make the beetle hungry or fed. Writes arrive fed. A 1 means the latest
stop had support from the **same active pursuit one tick earlier**.
Silence holds the answer. A new write replaces it.

Change the middle G to F. Both stories start by stopping a real pursuit.
On the final stop the hungry beetle had already paused in one story.
Two five-state machines that fit all 1,554 stories through tick four
give conflicting answers. Ten more reset questions repair the table.
An exhaustive comparison with the compiled clause and a separate register
model covers all lengths over these six events.

Try `python -m language_shelf.stop_wire --questions 1` and change 1 to 6.
The sender reports a code for the active pair or none. The receiver
also sees blank, ordinary write or which stop was requested. At a stop
it indexes the previous code's answer vector, then holds through blanks.
The compiler groups equal rows from probing the six plain follows.
For k allowed stops in this sweep, k+1 messages suffice. All k distinct
pairs and one inactive guarded write give the same public write from
reset and require distinct answers to some next stop. That lower bound
assumes a fixed code for current activity and pair, with no side channel
from earlier ticks. The public operation has k+2 values of its own.
Adding the moth stop breaks the old code because following the moth
and being inactive had shared a message.

The [lab entry](../log/2026-12-14/0315-relay-memory-for-delayed-language-questions.md)
compares recursive assembly, a grammar learner and one frozen neural relay.
No learned parser or live animal is involved.

### Two lessons on paths that never meet

~~~sh
python -S -m language_shelf.reset_replay LFQ RAS LF.RAS FSH GHAS
~~~

Each word starts fresh. The first reader accepts LFQ or RAS on the third tick.
A dot uses up a tick. The second reader answers the beetle question above.
Teaching the first reader only its latest mistake made it forget the other
one. Giving it LF and RA with a reset between them let it discover how both
ended. The saved readers run without that extra event. The [comparison](../log/2026-12-14/0326-reset-between-incompatible-lessons.md)
includes the simpler route when the source table is available.

## Follow-up — which pursuit came back?

[Try the compiled interruption and fresh-start comparison](EPISODES.md). A delayed stop can distinguish two pursuits with identical participants. Change the referring words or forget the first pursuit.

## Try moving the moth

Start with the command below from the repository root. This is a simulated
four-segment bug with frozen parts, requiring PyTorch and NumPy.

~~~sh
python -m language_shelf.eye_arrival --target 0.693 0.4 --seed 11
python -m language_shelf.eye_arrival --target 0 0.8 --seed 11
python -m language_shelf.arrival --x 8 --seed 11
~~~

The two numbers give the moth's forward and sideways offsets in metres.
The beetle follows the moth. After coming within a metre it hears
“resume the other one” and follows the light. Try the first placement.
The simulator and the length of the two-eye vector switch at tick 1.
Adding the brightnesses waits until tick 17. Move the moth to the side
and both eye rules can miss it. **Switch** is when the target changes.
**Hits** are the first arrivals at the active moth and light, in that order.
A missing hit stays null. **Exact** compares every recorded head position
and pair of eyes to the simulator-triggered run.

The third command moves the moth farther away and compares live arrival
with a replay of the old switch time. The old clock drops the first goal
too soon. Its 260-tick window is shorter than the 520 ticks above.

The compiler can use two states for “is anything active?” with relative
commands and one actor. Delivering the target to the eyes requires four.
The [experiment](../log/2026-12-14/0337-relative-pursuit-addresses-under-independent.md)
shows which messages survived, where the second cue comes from and how
two far lights can impersonate one near one. Experimental lead.
