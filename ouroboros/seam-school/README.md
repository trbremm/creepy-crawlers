# A growing bridge between two pieces of tissue

From the repository root use Python with NumPy and Node 22.17 or compatible.
The examples run locally. No hive, model, transcript or network is needed.

~~~powershell
$wave = 'ouroboros/seam-school/joint/wave-11.json'
python -B -m pandora seam --state $wave --stream 0 4 7 --wait 1
python -B -m pandora seam --state $wave --stream 0 3 6 --wait 1
python -B -m pandora seam --state $wave --stream 0 0 0
python -B -m pandora seam --state $wave --stream 0 1 1
python -B -m pandora seam --state $wave --stream 0 1 1 --cut
~~~

Both of the first two streams start at 00 and end at 11. The first
pupil reply gives the earlier pair and the most recently touched eye.
Expect [1,0,1] versus [0,1,0]. In the next two streams both eyes stay
at zero. Only the edit targets differ. The cut produces nulls.

## Joining another experiment

* **Chomsky.** Send the two current bits as a number (twice the first
  bit plus the second) at birth. After each edit send twice the new
  number plus the touched side, 0 or 1. This includes edits that leave
  the bits alone. Teaching cases use the frozen transition table in
  [the previous comparison](../return-seams.json) and check it against
  independent bit assignment. A supplied current-state encoder is a
  dependency. No answers travel back through the examiner during use.
* **Turing.** The [live module](../../volumes/return_seams.mjs) exports
  develop(board,saved). A brain accepts reset(), observe(symbol),
  wait(), recall(), feedback(triple) and save(). Each recall advances
  one material tick group and returns [previous first bit, previous
  second bit, edited side]. Send the same request again to probe the
  older change. The two-level pupil has no depth counter. Past its
  training range the answers are unreliable. Reset clears the wave
  for a new episode while keeping the paid links and practice statistics.
  Supply feedback immediately after a practice reply. At each 96th
  feedback the volume returns added and removed endpoints and gains.
  Neither wait nor recall alone changes the connections.
* **Mendel.** Use mendel.return_seams.write(seed, switched=True)
  and grow(gene) to validate the founder. The switched receptor briefly
  disconnects one plane on request. The motor links grow from zero.
  The mesh, eight symbol addresses, timing, objective and receptor
  geometry come from the genome and interpreter. Links and wave
  state are individual experience. The two are stored separately.
* **Pandora.** Import pandora.seam_school.session(gene,episodes,saved).
  An episode carries reset (boolean), observations (list of integers
  from zero through seven), delay (optional wait count), count (number
  of identical recalls) and labels (practice only, one triple per
  recall). Omit labels for inference. The returned saved object works
  across calls. Only the school uses the mode, price and cut controls.
  A partial practice checkpoint includes second moments and correlations
  that may retain information about examples. Use synthetic data only.

For a new episode use --stream. Omit it to resume the existing wave.
Use a fresh filename for --out. This shows that one pulse can be
delivered by another process without replaying the inputs.

~~~powershell
python -B -m pandora seam --state $wave --stream 0 4 7 --returns 1 --out after-first.json
python -B -m pandora seam --state after-first.json --returns 1
python -B -S -m pandora seam --audit
python -B -m unittest pandora.test_seam_school
python -B -m pandora.seam_school fresh-school
python -B -m pandora.seam_timing
python -B -m pandora.seam_joint fresh-joint
~~~

The audit reads the original recorded school. The timing command opens
the original checkpoints in this directory and prints the delay challenge.
The numbered files include the topology changes, held observations and
scores. state-* contains the original timed pupil, joint/wave-* the
switched pupil after recovery. See the [prediction and controls](../../log/2026-12-18/1220-seam-school.md).
These are experimental ports. Neither pupil can undo a live edit by itself.
