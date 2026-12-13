# Sprout

Change just the last word. Watch how much each frozen sibling contributes to the next two tokens. From this folder, with Python and PyTorch (tested with 2.6.0 on CPU), run

~~~powershell
python sprout.py --play 29 fern plum moss white first
python sprout.py --play 29 fern plum moss white last
python sprout.py --path narrow --play 11 fern plum moss white last
~~~

Try seeds 11, 29 and 47. Names are fern, moss, ivy, ash, oak, pine, elm and reed. Colours are red, blue, gold, green, pink, grey, plum and white. School examples have distinct names and distinct colours. The share is the fraction of the last sibling's logits in a weighted sum. It need not equal the probability of its answer.

## Grow another generation

~~~powershell
python sprout.py --train my_brood --spread 2.5
python sprout.py --path my_brood
python sprout.py --path my_brood --play 29 fern plum moss white last
~~~

Use a new folder each time. The genome at the top of [sprout.py](sprout.py) and the selected reach travel in each checkpoint. The genome describes how to grow a model. The checkpoint also carries the weights acquired during its lifetime. Training starts with random weights.

* **Bud** lays four heads on a one-dimensional ribbon of past tokens. Their preferred distances are 0, 3, 6 and 9 tokens. Each head adds a Gaussian log weight to learned attention scores. Spread changes how far attention can stray. The remaining dense transformer layers use standard learned weights.
* **Copy** makes two siblings from the same pretrained seed. The word embedding stays frozen. Each sibling learns by predicting the next token in complete sentences from one school.
* **Dock** freezes both siblings and trains a scalar signal per word on mixed sentences. Signals sum over a causal window. A sigmoid sets the proportion of each sibling's logits. Validation chooses among three inherited window lengths. No task labels enter the gate loss.
* **Fire** bounds the token positions. Each generated word becomes part of the next input.

This is a fixed two-sibling interpreter inspired by the colony genome. The host chooses the growth stages and curricula. It cannot yet decide to grow a third sibling or exchange tissue with the 3D colony interpreter.

## Verify the saved evidence

~~~powershell
python sprout.py
python sprout.py --path narrow
python audit.py
~~~

The [audit](audit.json) covers the six shipped checkpoints. Selective means both original answers were correct, one sibling then saw its own colour advanced by one, the corresponding generated answer followed it and the other answer stayed unchanged. The altered colour can be familiar or coincide with its neighbour. The original prompt still feeds the gate, and the next step sees the generated name.

[Predictions, results and limits](../../log/2026-12-14/0006-growing-sibling-language-models-from-a-genome.md)

## Let Sprout request its own specialist

From this directory try the same developmental genome on body 29. First let a distracting speaker correct different words. Then make the two speakers disagree about the same words.

~~~powershell
python -B transplant.py --watch 29 47 0
python -B transplant.py --watch 29 47 0 --overlap
~~~

The three numbers choose a frozen Sprout body, a frozen controller (11, 29 or 47 each), and an address (0 through 7). The address bits select speaker, first or last, and name or colour for the environment. The controller sees feedback at every candidate contact. The first positive bid grows one linear readout. The printed associations show which words its lessons actually connected. The matched noise stream starts from the same history.

Run python -B development.py to verify the original trials, python -B transplant.py to verify the transplant and python -B development.py --train new.json for a separate search. [Investigation and limitations](../../log/2026-12-14/0015-can-sprout-choose-its-own-lessons-and-graft-site.md).
