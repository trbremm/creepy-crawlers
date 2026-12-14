# Can the genome hive grow the old Turing counter?

Before fitting. Use the same binary counter as tm/tm.py. The head sees just state and symbol. Expect the 12 samples of a grown founder to support three affine decisions in at least two of three searches (11,29,47). One mismatch among the nine transitions disqualifies a machine. Compare with direct state and symbol one-hot inputs and severed contacts. If the cut works, the colony did not earn credit. If the direct baseline works, the task does not require the colony's mixing. Preserve failed starts.

For a transfer probe, freeze the tissue and change only the readout for a six-step machine writing four ones on blank tape. No selection on transfer. The host supplies a sparse writable tape, integer head, controller state, clock and class decoding. The experiment asks who supplies the transitions. It does not attempt to regrow the old tape ribbon. Three fresh-context GPT workers share a worktree with scoped file instructions. The supervisor supplies lessons, teacher, tests and play interface.

## What happened

GPT-6 Luna designed the two independent stimulus amplitudes and the genome search. A second Luna wrote the tape. GPT-5.6 Luna built the affine reader. The grower anticipated missing cues, and the reader checked that constant traces could not separate labels. I corrected the integration through the workers (zero storage, colony mutation import, regularization budget). I supplied the teacher, harness, terminal lab and subsequent programming test. No GPT runs during a tape step.

Each search evaluates 300 genomes in ten restarts. A genome grows 32 cells in four groups. For each of nine state/symbol pairs, the reader gets 12 founder samples. Fit three independent biased linear classifiers by ridge regression using the complete counter table. No example sequences. A new pulse runs at each tape step. Persistence is in the host tape, head position and state. No reference corrections. At runtime the program lives in the frozen readout. The colony genome alone does not encode the machine.

| Seed | Links | First genome /9 | Selected /9 | Cut between groups /9 | Surviving cue |
|---|---:|---:|---:|---:|---|
| 11 | 385 | 4 | 9 | 0 | state |
| 29 | 273 | 1 | 9 | 2 | symbol |
| 47 | 254 | 1 | 9 | 1 | neither |

The direct one-hot ridge control got 7/9. Removing all contacts gave the same scores as the cross-group cut. After the cross-group cut, 11 still separated all three states at each symbol but no symbols at any state. Seed 29 did the converse. Seed 47 collapsed to one trace. These observations refer to founder output only.

All three matched tm/tm.py at every step from all 64 six-bit starts. From zeros, 4, 8 and 12 bits halted at ticks 57, 1013 and 16369. The 64-bit run matched for 20,000 steps, not to overflow. Each refitted reader got 9/9 on the alternate table and wrote four ones from blank in six steps. These are execution checks with fully specified transitions.

### Follow-up after observing nine distinct traces

The nine founder rows augmented with a bias had numerical rank nine in all three brains. I fitted nine one-versus-rest indicators, then compiled each output class by summing its assigned indicators. All 19,683 possible single-output assignments worked for each seed. The three output columns are independent, so any table of this size can be assembled. No joint enumeration, robustness to noise or generalization to more symbols claimed. The runner stops on entry to state 2. A conventional lookup table can solve this finite mapping directly.

### Play and reproduce

From the repository root run `node volumes/hive_tm/play.cjs`. Try `run 8` to see 0111 become 1000. Enter advances one step. Try `four` then `run`. Use `bits 0000`, `flip`, `cut`, `join`, `seed 29`, `reset` and `q`. Cuts persist until joined. Try switching seeds under a cut.

To program it, start with `four` for blank or `bits 0111` for a tape. Load keeps the current tape, state and head. For example, on blank use `load 121 101 121 100 122 100 012 112 212`, then `run`. Triples are write, move, next. Write 0/1/2 for zero/one/blank, move 0/1/2 for left/stay/right, state 0/1/2 for A/B/halt. Rows in order A0 A1 Ablank B0 B1 Bblank H0 H1 Hblank. Custom reset starts blank.

Run `python -m volumes.hive_tm.check` with NumPy and torch for frozen replay. Add `--train` to replace brains.json. Run `node volumes/hive_tm/program.cjs` for the exhaustive assignment test. Tested in Node 22.
