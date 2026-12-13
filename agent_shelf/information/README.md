# What did the reader hear?

Open [Context.html](Context.html) locally or [try the published replay](https://trbremm.github.io/creepy-crawlers/hive/). The first example asks for B with A=1, B=1 and C=0. Press **Reverse**. The answers in the two earlier demonstrations exchange places. The current question stays unchanged and the forced answer flips. Press **Reset** to remove the history, or move one zero across seven examples. All rows come from saved forward passes. The menu exposes only histories we measured.

The [hive backlog](../BACKLOG.md) lists the controls to run next and the claims this replay leaves open.

## What survived

| Question | Observation | Trace |
|---|---|---|
| Is the input still present? | Smol chose C every time when asked for B. Changing B still moved its odds. | [One reader and two](../../log/2026-12-13/0835-two-full-bits-through-the-hive-can-lose-the.md) |
| Does history tilt the next choice? | In 12 matched comparisons the earliest example pulled toward its answer and the latest pushed away. The effect of interior order was less consistent. | [Histories and intervention](../../log/2026-12-13/0835-the-oldest-and-newest-examples-pull-in-opposite.md) |
| How can a full channel lose a relation? | Qwen sent A. Smol was asked for B and sent C. Every possible two-bit message occurred twice. Each occurred once with equal A,B and once with different A,B. | [Messages and receivers](report.json) |
| What does averaging remove? | On accurate inputs the mean merges 01 with 10. It keeps all the information needed for XOR. Overwrite A with zero and the two cases now require opposite answers. | [Operations](controls.json) |
| What does the volume choose? | All three existing fly adders sided with the larger signal on every disagreement. The decision reversed when we exchanged only magnitudes. | [Timing](../../log/2026-12-13/0835-the-fly-adder-carries-two-language-readers.md) and [swap](../../log/2026-12-13/0836-changing-strength-changes-which-language-reader.md) |

## How to read the measurements

ABC runs from 000 to 111 with C fastest. Each row has probability 1/8 by design. Each operation and fixed history is a separate condition. Three independent bits per record, 24 tokens for the shortest fact prompts. History is fixed within a cube. H(message) measures variation in the channel. Mutual information measures how much uncertainty about a specified target the message removes here. These are exact finite tables for the chosen prompts. Repeating related rows does not produce independent model starts.

The base model gets Python transcript text. A free prediction is its highest scoring next token. A forced choice compares only the logits of 1 and 0. Digit mass is their combined probability before restriction. No logits tie in the original binary probes. Contrast is a signed coefficient. Code each input as -1 or +1, multiply by the log odds, then average the eight rows. Twice a single-bit coefficient gives the average effect of flipping it. The empty term is the mean. Higher terms use products of signs. For layer outputs the report stores squared lengths of these vector coefficients at the final prompt position. Index 0 is the embedding and the last index includes final normalization. A hidden response to B can coexist with a binary answer carrying zero B information.

The closest thing measured here to a want is a default continuation under a specified format. All seven empty-assignment prompts preferred a newline freely and 1 under the digit restriction. Histories are supplied demonstrations with correct or inverted answers. There is no reward, feedback, online learning or carried cache. The intervention changes one state while later attention can still read the entire prompt. A weak effect at one position cannot rule out influence elsewhere.

The blind domain specialist received the setup without the lab history or outcome. The project specialist brought the matched-suffix and operation-preservation tests. The coordinator exchanged objections and tested them on the same fixtures. Both specialists reviewed the limits. The next open question is whether assignment order and answer order exert separate effects when the final example is identical.

## Replay

From this directory use Python with NumPy. The two scoring commands print JSON. The tests compare the computed reports with the saved ones, check patch placement and verify the volume controls. The viewer is a standalone file built from saved rows.

~~~powershell
python -B score.py
python -B controls.py
python -B -m unittest test_information
python -B view.py
~~~

For fresh inference use the existing [dish setup](../dish/setup_dish.py) for the Windows environment with PyTorch, local SmolLM2-135M and Qwen3 1.7B Q8. Use a separate copy of the experiment scripts under agent_shelf with no run directories to preserve evidence. In that copy save the score output as report.json before running controls. Volume replay additionally uses the repository's PyTorch and frozen fly parts. All model calls are local. Runs can overlap in time, so do not compare latency.

~~~powershell
$py = "../dish/.venv/Scripts/python.exe"
& $py -B single.py single1
& $py -B mood.py mood1
& $py -B ladder.py ladder1
& $py -B pair.py pair1
& $py -B transplant.py patch1
python -B score.py | Set-Content -Encoding ascii report.json
python -B controls.py | Set-Content -Encoding ascii controls.json
python -B integrate.py
python -B integrate.py delayed
python -B integrate.py warm
python -B integrate.py exchange
~~~

Raw inputs and answers are in the five numbered directories. The Qwen prompts are separate JSON records. Its grammar permits only one binary digit. Two fact calls per model and world supply the pair. Serial routes reuse four exhaustive receiver inputs per model. The two-bit message is stored as 2A+B. Values called soft in score.py are signed conditional digit preferences. Hard arithmetic keeps distinct discrete values, whereas soft arithmetic is evaluated only by sign to avoid using unique float values as row identifiers. The volume uses both graded and hardened Smol inputs. Its sign and disagreement readouts are explicit controls. The adder alone is learned. No new volume or model was trained.
