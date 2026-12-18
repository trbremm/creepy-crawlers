# When should Escher look again?

![Same visible ends, opposite centres](twins.png)

These are readings from [two trials](varied/trace.json) with identical
visible pixels. The pupils have never seen either middle during training.
The blind pen joined both. The other pen asked for row three in both cases.
That one reading supplied the only evidence that distinguishes them.

## Try removing the middle

From the repository root with Python and Node 22, replay the frozen school
offline. The last test file includes a trial with the hidden array physically
absent. It also checks that changing the eyes left both pen checkpoints intact.

~~~powershell
python -m pandora.escher_seam --out escher/seam/varied --replay
python -m unittest pandora.test_escher_seam
~~~

For new checkpoints and a second evaluation with new noise and approach
directions, use fresh directories. The two schools differ only in eye practice.

~~~powershell
python -m pandora.escher_seam --out straight-run
python -m pandora.escher_seam --out straight-run --fresh
python -m pandora.escher_seam --out varied-run --varied
python -m pandora.escher_seam --out varied-run --fresh
~~~

To redraw the recorded example run `python -m escher.seam_plate` with
Playwright and Edge. In [the trace](varied/trace.json), compare `intact`,
`denied` and `invert`. Each triple gives the initial action, the returned
sample if any and the last action. Zero leaves a blank. Actions 1 through 5
paint one site. Actions 6 through 10 ask for the corresponding row. A denied
request stays unresolved.

## What travelled between the pupils?

The same frozen Escher eye lives on both sides. Each senses a 5 by 5 noisy
patch in local coordinates facing the middle. Six possible signals per side
report no contact or one row. The centre pupil receives one dedicated
receptor per signal. No pulse means a cut wire. It has no raw image.
If its hand requests a row, transport supplies just that pixel and a
reading-present flag. The same hand acts again with the two signals and
the reading. Each look starts at rest with six sensory and three motor
ticks. The two eyes can run in parallel. There is no learned recurrent
memory of the first look in this experiment.

The school supplies categories, examples, the single-look budget and
teacher actions. The three live volumes choose their outputs. The eyes
are calibrated separately from the receiver. The blind pen is trained to
continue aligned ends. The other pen is taught when and where to ask.
No model service participates. This is a bounded sensing experiment.
A small fixed rule reaches the same final accuracy using fewer or equal
samples. Neither approach can know the secret pixel without information.

[First school](results.json) · [Varied practice](varied/results.json) ·
[Fresh cases](varied/fresh.json) · [Lab notes](../../log/2026-12-18/0956-escher-across-a-hidden-seam.md)
