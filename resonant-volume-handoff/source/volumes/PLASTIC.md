> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# Plastic volumes · experimental interface

[Prediction and evidence](../log/2026-12-15/plastic-seams.md) ·
Try the joint (original reference `../docs/energy/contact.html`) · [Receiver](receiver.py)

A deformation can change what crosses a contact. The same change can
also leave a state for a later signal to encounter. This line starts with
the T1 material geometry and the paired shelf receiver. It is an isolated
experimental port, outside the installed behavioural route.

## What lives where

* [Tissue](material.py) holds current points, rest lengths, chemical state
  and field activity. Its proximity graph supplies mechanical neighbours.
* [Geometry](deformation.py) measures relative XYZ motion, extension,
  transverse displacement, hinge motion and coupling changes separately.
  Always declare the frame. The neural kernel has a preferred axis.
* [Seam](insulation.py) exchanges three-vector differences symmetrically.
  Each bond holds a slowly relaxing second moment of local relative
  displacement. Its trace controls passage. A tensor variant keeps the
  direction. Both share the same write. Their rates are per observation.
* [Fibre and roll](transport.py) convert signed extension and hinge change
  into changes of orientation. The first carries a tangent along the
  shortest arcs on a sphere. The second rolls a free frame about two
  axes. This is a geometric computation in joint coordinates. It does
  not model literal biological fibres or insulation.
* [PlasticPort](plastic_port.py) updates these states from point motion.
  On settling, the same completed turn updates a pair of frames on
  opposite sides. Its probe can read the original path, the projection,
  a single rolling frame, or the difference of the two compositions.
* The [receiver](receiver.py) turns incident forces into spring motion
  and lets a frozen field read the motion. The school can train a linear
  head. Inputs contain no scores, time labels or answers.

## One minimal experiment

Run in a Python shell from the repository root. This reuses the existing
Mendel pairing and one synthetic trajectory. No recorded robot data needed.

~~~python
from pandora.insulation import setup
from pandora.transport_lab import loop
from volumes.plastic_port import PlasticPort

donor, receiver, head = setup(1)
port = PlasticPort(donor, receiver)
frames = loop(1, 0)
for x in frames:
    port.visit(x)
port.rest()
print(port.layer.passage().mean())
print(port.contact("turn").max())
saved = port.snapshot()
for x in frames[::-1]:
    port.visit(x)
port.rest()
print(abs(port.contact("turn")).max())
port.restore(saved)
~~~

The turned fibre undoes its motion. The fading second moment continues
to accumulate. These are two different answers to what the same event
should leave behind. For a live source use
`(donor.xyz - donor.origin)[donor.cells]` on every observation.
Use the same geometry and seed on restore. The explicit return to rest
is a test fixture. It supplies event boundaries. A sensor for detecting
those boundaries has yet to qualify.

For continuous operation, [the second test](../pandora/continuous_port.py)
applies `port.compose(rotation)` directly at each increment without
calling `rest`. Within-event changes contribute to both paths as well.
This variant was sensitive to the final movement. Keep its checkpoint
separate from the reader for completed events.

## Which state to use

| Question | State | Counterexample to check |
|---|---|---|
| Which neighbours moved differently? | Local second moment | Rigid rotation of the whole object |
| Which way around did the joint move? | Tangent of a tilted socket | A path exactly retraced |
| How much passes? | Squared in-phase projection | Opposite turns have the same opening |
| Which completed event came first? | World and local compositions | Identical or same-axis turns commute |
| Where did precision matter? | Signs before or after differencing | A decoder may invert while retaining information |

There is no general reason to keep every state. For a future compiler,
lower one declared contact law and a declared receiver. Record its units,
frame, scale, sampling rule and checkpoint. Keep the weight and energy
budget of the simpler alternative. Admission to the genome language,
development of the laws themselves, autonomous segmentation and continuous
two-way coupling remain open.
