# Transformer shelf

## Growing a moiré vocabulary

Run `python -m transformer_shelf.fringe_verify` to check the archived
genomes against direct angles. To try the frozen policy, run this from
the repository root in Python. Change the price from 0.5 to 2.5 and
watch the fourth wave disappear on a ten-name ring.

~~~python
from transformer_shelf.fringe_growth import load
from transformer_shelf.fringe_replay import develop
from transformer_shelf.dialect import ROOT, freeze
team = freeze(ROOT / "stage29.pt")
print(develop(10, 0.5, load(11), team)["history"])
~~~

[School and limitations](../log/2026-12-14/0150-can-the-hive-grow-a-moire-language.md) · [All growth traces](fringe141/growth.json)

## Can two hives exchange memories?

Run `python -m transformer_shelf.dialect_audit` from the project root.
Two [Sprout](../agent_shelf/sprout/sprout.py) teams learned different
names for the same four states. [The replay](dialect_audit.py) swaps
partners between edits, first with the raw message and then with a
translation. For a read-only check use `python -m transformer_shelf.test_dialect`.
[Study and school](../log/2026-12-14/0137-can-a-compiler-teach-the-hive-a-private-language.md) · [Frozen results](dialect139/report.json)

## What survives the next genome edit?

In the [message lab](../docs/volume/reread.html?lab), try design 4 with now11.
Toggle stride, then bypass the pair. [Notebook and replay](../agent_shelf/information/reread140/README.md)
cover the frozen prose writer, small communication schools and shortest
counterexamples in the colony interpreter.

[Geometric socket replay](socket_probe.py) with [two calibration symbols](../log/2026-12-14/0200-can-a-geometric-socket-carry-the-private-hive.md).

## Detect a changed reference before decoding

The [frozen monitor](reference.py) retains one bit alongside the two
relations. It learns to flag a different reply for the same requested
lane. The lane number is supplied. The detector cannot authenticate a
source or establish which answer is true.

~~~python
import torch
from transformer_shelf.packet import Packet
from transformer_shelf.reference import Monitor, guarded

block = Packet("relations")
monitor = Monitor.load("learned", 11)
old = torch.tensor([[1, 0, 0], [0, 1, 1]])
wire, tag = block.send(old), monitor.seal(old)
lane = torch.tensor([0, 0])  # both ask A
reply = torch.tensor([0, 0])
print(monitor.alarm(wire, tag, lane, reply))  # True, False
print(guarded(block, monitor, wire, tag, lane, reply))  # only row 1
~~~

Change both replies to 1. The accepted row switches. Use the same
checkpoint at both ends because each seed can learn a different tag.
Run **python -m transformer_shelf.reference_replay** to reproduce the
[measurements](reference125/report.json) or see the
[study and controls](../log/2026-12-14/0044-hive-reference.md).

## Two bits before the question

The [hive experiment](../log/2026-12-14/0036-hive-computation-info.md)
compares four ways to send three binary replies through a two-bit channel.
The next worker may ask for A, B, C or whether AB, AC or BC differ.
Try changing the anchor reply from 1 to 0 below. Every single answer
flips and the three relationships stay the same.

~~~python
import torch
from transformer_shelf.packet import Packet

part = Packet("relations")
wire = part.send(torch.tensor([[1, 0, 0], [0, 1, 1]]))
print(wire)  # both send 11
for anchor in (1, 0):
    def ask(rows, lanes):
        return torch.full_like(rows, anchor)
    print([part.receive(wire, q, ask)[0].item() for q in ("A","B","C","AB","AC","BC")])
~~~

[Packet](packet.py) takes an integer tensor of binary triples. The receiver
sees only the two lanes and the question. Without a callback it votes by
uniform majority, ties to zero. A callback receives batch rows and requested
lane indices and returns one binary value per request. The **raw** code
sends AB. **relations** sends their XOR and the XOR of AC. **balanced**
splits rereads evenly across single and pair questions on the ideal cube.
**immediate** maximizes unaided accuracy and rejects ambiguous requests
that a single read cannot resolve. These are designed codes executed by
the frozen branch selector. All endpoints share the codebook.

Run **python -m transformer_shelf.channel** for the [exact search](channel.py)
or **python -m transformer_shelf.hive** for the [saved Smol replay](hive121.json).

## Individual blocks

Try changing the selector while keeping its two values fixed. Run from the
repository root with Python, PyTorch and NumPy.

~~~python
import torch
from transformer_shelf.radial import radial
from transformer_shelf.fields import runner
from volumes.tensor_ir import original
from volumes.field_board import compile_board

choose = radial("branch", seed=11)
print(choose.bits(torch.tensor([[0, 0, 1], [1, 0, 1]])))  # 0, 1

wire = runner(compile_board(original("relay")))
for x in [.5, 0., 0., 0.]:
    print(wire.step({"signal": x}))  # first, second, extra_tick
wire.reset()
~~~

Run **python -m transformer_shelf.check** to replay comparisons and print
the unit-gain control. [Measurements and limits](../log/2026-12-14/0013-volume-transformer-core.md)

## Inventory

| Source | Transformer part | Contract |
| --- | --- | --- |
| [Scalar engine](../volumes/engine.py) | [ScalarBlock(op)](scalar.py) | One operand per final-axis lane. add, mul, half (negate), clip, threshold, select, nonzero, latch. Flags are 0 or 1. Latch takes previous, set, reset with reset priority. Caller supplies delay. |
| [Relay](../volumes/boards/relay.json) | [FieldBlock(part)](fields.py) | relay_avg_s3, density 1. Signed x padded with zero y, 32 activities. |
| [Fly adder](../volumes/boards/fly.json) | FieldBlock(part) | Two local arrows flattened as ax, ay, bx, by. Seeds 1 through 3, densities 1 and 2. |
| [Reader](../agent_shelf/information/volume_reader.py) | [radial("reader").bits(x)](radial.py) | Previous agreement, stored bit, query bit to agreement. Start at 1. |
| [Branch](../agent_shelf/information/branch.py) | radial("branch").bits(x) | Selector, left, right to one bit. 1 chooses right. |
| [Byte scanner](../agent_shelf/information/raw_volume.py) | radial("raw").scan(phase, byte) | Integer tensors for phase 0 to 7 and ASCII 0 to 127 to next phase and tape command. Start at 0. Tape execution remains external. |

The nine source radial checkpoints passed their local schools and remain
experimental pending independent shelf verification. Radial seeds are 11, 29 and 47 at the schools' fixed density-one placements.
Use float64 for direct block inputs and binary integers for bits. FieldBlock
takes (old, drives) and returns (new, arrow). Start with zeros of width
block.size. The runner handles reset, typed ports, one independent state per
instance, delays and mixed boards, including the original dip-to-arrow adapters.
It shares the volume scheduler. Each recurrent update uses the **previous**
field, so the first impulse response arrives one tick later.

## How the conversion works

[SignedAttention](attention.py) treats each source activity as a value token.
For each receiver split the learned row into positive and negative magnitudes.
Their logs are fixed positional attention biases. Softmax averages each group.
Multiply each average by the group's original total and subtract the negative
contribution. Empty groups have zero gain. This recovers the signed sum before
the frozen tanh, leak and readout. Independent examples share the same attention
map. No output lookup table or fitting is involved.

Scalar blocks are constructed operations. Selection masks a value token,
multiplication uses the difference of two squares, and comparisons use hard
pointwise tests. Keep clip limits nonnegative. Floating arithmetic can lose
small products or change decisions near a boundary. Use the original engine
when exact rational arithmetic matters.

These are explicit positional attention modules with task-specific activations
and state. They were checked on CPU with fixed inputs. Language-model insertion,
learned content routing, long-run stability and live animal behavior remain open.
The [volume index](../volumes/SHELVES.md) retains the source checkpoint ratings.
