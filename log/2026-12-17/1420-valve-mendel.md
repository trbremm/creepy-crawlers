# Does inhibition follow experience when source chemistry stays put?

Lab 217, Mendel, prediction at e916f3e5. Lookup branch valve relay found
no direct shelf match. Reuse 1407-valves, its matched Shuffled control,
school training and gap-two pair scorer. I expect matched histories to
win both ways, ties to close strict valves and two reversed epochs to
restore paired responses after one forward epoch. Equal ordinary recovery
would remove the case for strict valves here. Test seeds 237-240.

## Fixed-input replay

Run `python -m pandora.valve_mendel` and compare parsed stdout to
[per-seed counts](../../pandora/results/valves/1420-valve-mendel.json). Each letter repeats the same
512 training walks, forward or reversed. Transpose outgoing counts for R,
keeping the original chemical tag on every visit and clearance at the
original ports. This is a checkpoint intervention because develop requires
a registered inlet. Checkpoints round-trip through Relay.restore. Chemistry
matches within epoch count and increases across epochs. Hold the genome
fixed within each route. Test both directions on the same 512 probes per
seed times three questions. Both pulses must each emit exactly once with
the correct sign. New means the full walk was absent at that inlet during
training. These 183 weighted cases can share edges and are not independent.

| History | Strict F / R of 6144 each | Ordinary F / R | Strict new F / R of 183 |
| --- | --- | --- | --- |
| F | 6083 / 4 | 6083 / 4 | 139 / 4 |
| R | 4 / 6079 | 4 / 6079 | 4 / 137 |
| FR | 1 / 1 | 0 / 0 | 1 / 1 |
| FRR | 1 / 6076 | 0 / 0 | 1 / 126 |
| RFF | 6080 / 1 | 0 / 0 | 128 / 1 |
| RRR | 1 / 6076 | 1 / 6076 | 1 / 126 |
| FFF | 6080 / 1 | 6080 / 1 | 128 / 1 |

The supplied strict comparator selects the historical majority. During FR
it closes all links. After FRR it restores the same score as RRR. Ordinary
contacts keep both ways open (1926 vs 963 directed links across four seeds)
and silence 6141 second pulses versus 11 for strict on reverse probes.
Equal training and storage therefore leave unequal active wiring. Random
orientation on the same 963 bonds scores 481 after FRR on R, 481 after
RFF on F. Neither comparison establishes that counting is essential.
The switch repeats identical walks so the majority reversal is built in.
No new physical inlet, autonomous learning or live body was tested.
Retire strict here if a one-link-per-bond last-use rule matches recovery,
new-walk success and silence under noisy interleaved reversals.
