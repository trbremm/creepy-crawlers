# Which lesson earned a permanent place?

Fresh exploratory assignment 130. The [brief](BRIEF.md) asks whether the lab's workflow could help a self-assembling language hive discover what to learn next. I tested a smaller decision. After paying for several trials, which repair should we keep next?

From the repository root with PyTorch and NumPy installed, run

~~~powershell
python -B sandbox/experiments/next_lesson/lesson.py
~~~

Compare stdout with [the first run](first.jsonl), one JSON object per seed. The time goes to stderr. See [the prediction and locked design](PREDICTION.md). No tuning or discarded runs. CPU PyTorch 2.6.0+cu124, one thread, about 18 seconds excluding imports. Six new 10,422-parameter Sprout Buds per seed, each trained for 120 AdamW steps on 16 labelled pairs. Each policy gets the same models and feedback. The policies differ in which scores they use. Replay retrains the auditions from seeds 1000 times the world seed plus channel index starting at zero.

## Watch the shelf change

On seed 47 the reviewer first keeps the new model for speaker e. That changes the next choice. Speaker a can now borrow e, which gains eight review answers. The manager prefers reuse on a tie. Finally it assigns d and b to old donors B and C. Channel f's new model gained eight correct answers in training but lost eight on review. Leaving it on A got all eight fresh prompts right.

| World | Default A | Always grow | Fit only | Review | New parts kept by review |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 | 19 | 21 | 35 | 48 | 1 |
| 29 | 21 | 17 | 32 | 48 | 1 |
| 47 | 19 | 19 | 33 | 48 | 1 |
| Correct / 144 | 59 | 57 | 100 | 144 | 3 total |

Always growing kept 18 models and fitting alone kept nine. **All 44 extra correct answers over fitting alone came from channels with corrupted teaching examples.** Fitting alone already found the same new operation and donor routes. Clean review protected the original behaviour there. Original donors also retained 384/384 direct answers by construction, with frozen weights and no changes to their direct ports.

## What supplied the behaviour

Each speaker is a supplied channel ID. The runtime lookup routes its two tokens (one of eight names then one of four verbs) to one causal transformer. Each invocation starts empty and returns the unrestricted last-position argmax. Non-name outputs count as errors. Existing [frozen Buds](../blind_assembly/frozen/) A through D previously learned their complete 32-pair tables. A is the initial route. The teacher reconstructs the original tables from the saved world seeds and shuffles six channels. B and C each appear once, A twice with eight of sixteen fitting labels shifted by one name, and a new random name permutation N twice. N ignores the verb. Both N channels have identical examples. They test sharing and count as one new task per world.

Each name gets two fitting verbs, one clean review verb and one fresh verb, shared across channels. A world uses 96 fitting and 48 review labels, then 48 clean test answers. Fresh pairs are unseen by the assembly procedure and new models. The old donors have seen their own entire tables. Answers across channels are correlated. These are three synthetic worlds on fixed inputs.

The handwritten builder fits a categorical selector by choosing the shelf donor with most fitting hits per pending channel. The school also trains a full Bud per channel on all fitting answers, including successes. The reviewer compares each proposal to A on separate labels. A greedy manager accepts the largest gain of at least two answers, favouring reuse on ties, then later channel letters. It freezes that route and opens the updated shelf to all pending speakers. Fit only uses training gains instead. Always grow installs every audition. In the logs uppercase keys name old donors, lowercase keys name auditions and N in truth denotes the novel teacher. Trace deltas give training and review gains over A.

The experiment supports choosing what to retain from a supplied menu with reliable feedback. The workflow, speaker boundaries, candidate jobs, clean review set, tie rule and stopping threshold all came from outside. No training cost was saved. Whether a hive could choose which trial to fund before training, invent a missing job, or notice an unmarked speaker change remains open.
