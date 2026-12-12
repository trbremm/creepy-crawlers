# Research backlog

Use [ROADMAP.md](ROADMAP.md) for standing decisions and the history of each line. Use this backlog to choose the next experiment. Start where the evidence first breaks between sensation, need, reaction and action. Advance a result only when the comparison warrants the next rung. The [school guide](SCHOOLS.md) gives the protocol.

## 1. Foundation

### 1.1 Grow a working circuit

- **Gap.** Existing density tests compare independently constructed circuits. They do not establish that a circuit can grow while retaining what it learned.
- **Next test.** Once a support-to-lift reaction works, grow its existing fields while holding learning paused. Preserve the port, density-averaged links and old activity. Compare the same support, brief pulse and release traces before and after growth for sign, magnitude, latency and recovery. Then compare body-only growth with body-and-circuit growth at matched learning exposure. Add a new sensory region only after the old reaction survives.

### 1.2 Preserve address, permission and memory as separate signals

- **Pain point.** The exact eight-leaf reference accepts late valid writes and rejects withdrawals. The frozen shelf ring misses the one-tick read deadline even under direct drive. One half-density geometry also let a rival inside the 128-leaf router's aperture.
- **Next tests.** Measure a consumer's actual write-to-read interval before replacing its exact memory. Diagnose the ring's response and sender/receiver delay separately. For directional routing, compare intended-receiver coverage with rival rejection under fresh placement jitter. Withdraw the old choice, challenge stale activity, and test repeated writes with the same value.
- **Parked.** The antenna's close-read handoff still misses opposite-turn overwrites. Return when a shelf fast tier passes the consumer deadline without emitting the stale direction.

### 1.3 Integrate sensation, wanting and action

- **Research question.** Can one local rule tell which changes fit the creature's own action and which call for a new reaction? Compare sensed change with the change predicted from body state and the issued action. Include changes that happen without an action, such as a push, a shift in support, or a load pulling on a held object. Use the creature's current wants to decide which evidence reaches which reaction. For example, the same pull may call for holding on or letting go, depending on whether the creature still wants the object.
- **First test.** Use the [BOLT tap replay](#4-other-creatures) to compare raw sensation, a body-aligned reference, and a prediction of self-motion. Then replay the same sensory history with different active wants. Score correct routing and false triggers before testing what action the body chooses.
- **Transfer test.** With the biped, compare a deliberate weight shift with a similar pressure change caused by moving support. With a tentacle, compare its own pull during carry with a similar bend or pressure change caused by a fish pulling back. Keep the rule fixed and change the sensory inputs, body reference, and reactions. Find any pair that the shared rule treats alike even though it calls for different responses. Check the surviving rule in a live body where the response changes the next sensation.

## 2. Human biped

### 2.1 Support before the first lift

- **Pain point.** Six touch-triggered lift attempts produced no clearance. Peak load on the stance foot was 68% of body weight against a 75% target, while the other foot never fell below 31% against a 20% limit.
- **Next test.** Compare a toddler-proportioned body with an adult-proportioned body at matched height and mass. Vary stance width independently and use the same normalized diagnostic weight shift. Score actual load transfer, clearance and recovery on both sides. A stand-in may establish physical feasibility at the support port. Then ask which attainable local cue should make the creature want to lift.

### 2.2 Learn, then grow

- **Dependency.** Proceed after a free toddler body can unload one foot and repeat a supported step.
- **Next test.** Let the same reaction learn from continued or lost support during small live attempts. Grow the body gradually between bouts while carrying learned state forward. Compare ongoing adaptation, frozen learning, and a fresh adult start. Report how many attempts recover the step and whether the same reaction still works. Pair with 1.1 to separate learning transfer from neural growth.

### 2.3 Slopes, stairs and turns

- **Stairs and slopes.** A riser struck the front of the foot hard while providing no upward sole support. The tested signals only distinguished the edge at impact. First test directional sole pressure and gravity reference at a supported lift. Test anticipation separately from recovery. Live slope and step transfer follow flat support.
- **Turns.** A head swivel reversed apparent target side in the fixture. Spine and neck angle corrected the bearing in all 144 comparisons. Connect that reaction to a supported step only after flat gait, then test mirrored physical turns with equal turn need.

## 3. Tentacles

### 3.1 A firm grip that goes nowhere

- **Pain point.** In six seeded Feeding runs, 18 of 20 failed catches still had contact when carry time expired. The two slips occurred on the same tick with post-grab fish thrust removed. Renewing a wrap from migrating pressure added contact time and reduced deliveries from five to four.
- **Next test.** Replay a matched secure hold and stalled carry with the same wanting and similar pressure. Identify an animal-available progress cue. In one reachable stalled fixture, test a physically viable alternate carry with the grip held constant. Score changed reaction and mouth delivery separately.

### 3.2 Slipping versus moving contact

- **Gap.** Pressure migration gave no advance warning in two stock slips from one fish. Post-loss contact detected separation sooner than the game state but opened zero qualifying regrasp windows in 12 recorded trials.
- **Next test.** Compare local motion opposing continued hold with pressure alone on fresh independent slips and matched maintained grips. Demand lead time while contact remains. Show that any changed reaction can still reach a useful movement before trying a new policy. Use loaded-versus-quiet replay as a condition that changes bend without necessarily losing grip.

## 4. Other creatures

- **Fly.** Keep present bearing in the rejoin board. A lead improved fixed-input bearing prediction but gave a median 0 ms live recovery gain, even after real spacing exits. Revisit only when a specific sensory delay or motor failure is measured.
- **Foraging.** Visit age cut stale returns but missed useful ones. A perfect persistent-source observation only cleared the chooser gate on one of three fresh schedules, and the bug's eye receives ripe food rather than bare sources. Reopen when a body-available source cue can be measured.
- **BOLT.** Live effort and directional anticipation have different jobs. The tested effort cue did not tell a stale forecast from useful sideways motion. Hardware commissioning still needs measured clear-floor response, telemetry axes and timing before a load or recovery claim.
  - **Future research — learn the meaning of shell taps.** With the BOLT stationary and motors off, record raw accelerometer samples and packet timing for one tap, two quick taps, and two spaced taps. Include quiet trials and nearby surface taps. Compare the current 10 Hz setting with faster delivered streams and check rhythm detection on fresh recordings.
  - **Integration lobe.** Use attitude to express each acceleration sample along and across gravity. Use estimated momentum and expected self-acceleration to judge how much of that signal the body's own motion can explain. Route motion evidence to body awareness and candidate external impulses to tap timing. On fixed replays, compare raw axes, gravity alignment alone, and gravity alignment with motion context. Use matched shell taps at different body angles and matched rolls with and without taps. Advance if the lobe preserves tap timing across poses and reduces false taps during self-motion.
  - **Learning test.** If the two-tap rhythms are distinguishable, pair the quick pair with a chance to explore. Then present each rhythm alone and measure whether the paired rhythm increases the urge to explore before movement is available. Compare with an unpaired control given the same exposure to taps and exploration.

## 5. Infrastructure and publication

- **Ready reference.** One public build-and-verify workflow covers the exact latch and the frozen CPU fly board. Keep the clean-checkout quickstart and both CI cases green.
- **Next compiler rung.** Expose which runner was selected, the matching profile, and the fallback reason. Then verify one reusable frozen relay first alone and then in a small board. [Compiler sub-backlog](volumes/BACKLOG.md)
- **Optimization pain point.** Pruning the fly removed 64 operations per update and retained fewer slots, with no reliable speedup. Leave the full runner as the baseline. Require measured runtime gain and preserved consumed outputs before promoting another cut.
- **Publication gap.** Research branches should carry provenance, failure conditions and reproducible traces. Integrating a replay and changing a toy's default controller are separate decisions. Check Pages asset URLs after a replay merges.
