# What did 15 mean?

In pair 11 a sender looking at (2,0) sent 15. Its partner heard (2,1). Pair 22 used 15 for (0,0), pair 33 for (2,2). All three invented a useful yet incomplete dictionary. The dictionaries live in the learned interfaces. The language models stayed frozen.

## Try it

Run in this directory with Python 3.13, NumPy and Torch 2.6 on CPU.

    python replay.py
    python replay.py 11 6
    python replay.py 11 6 12

The first command checks the saved messages and answers against first.json using the six saved models and three interface files. Arguments select a pair, a world (0 to 8, first attribute times three plus second), and optionally a replacement symbol (0 to 15). In the last command keep the world (2,0) and change only what arrives. Symbol 12 evokes (2,2). The first answer should stay 9 and the second should turn from 0 to 17. The intended second answer was 16. No symbol can undo a distinction already lost by the sender without another source of information.

To retrain without overwriting the first attempt, run from a new empty directory below this one with `python ../run.py`. Compare the new first.json to the original. The script writes checkpoints into the current directory.

## What learned

Two independent GRUs learn next-token prediction on the same small grammar with separately shuffled vocabularies, separate initial weights and separate training. Each sentence contains an opener, two nouns with three choices each, a question asking for one noun and a reply in separate tokens. Nine openers give nine versions of each world. One version per world is held out from language training and sender play. All six models got all final reply tokens right on training and held versions. This is a deliberately easy change in wording. Every world was familiar.

During play the sender privately asks its frozen model both questions. Its two predicted token IDs index a trainable distribution over 16 symbols. One symbol crosses. The receiver chooses a private noun pair from a second trainable table indexed only by that symbol. Its frozen model sees a fixed opener, that pair and one random question. A referee compares the predicted token with the intended answer in receiver vocabulary. Both tables use this same binary success bit in a local policy gradient update with baseline 1/3. Each pair plays 3000 batches of 96. Frozen predictions are cached during training. Replay queries the actual networks.

The grammar, shared underlying task, two probes, legal prompts, one-symbol channel, referee and update rule are scaffolds. No symbol meaning is supplied. The tables could solve this game with deterministic lookup substitutes for both language models. This establishes one way to coordinate their interfaces, without evidence that language pretraining is necessary or that the models can invent a language unaided.

## First exploratory run

Greedy decisions on nine held sender versions times two questions, scored before and after play. The held probes were monitored during training. No selection, retuning or independent confirmation run.

| Pair | Before | After | First question | Second question | Symbols used |
|---|---:|---:|---:|---:|---:|
| 11 | 5/18 | 17/18 | 9/9 | 8/9 | 8 |
| 22 | 5/18 | 16/18 | 9/9 | 7/9 | 7 |
| 33 | 8/18 | 17/18 | 9/9 | 8/9 | 8 |

A uniformly shuffled match gives exactly 6/18 in expectation, averaging all world and symbol pairings. Swapping partners gave 4 to 7/18 across six directed joins. Holding the question fixed and inserting a donor message with a different intended answer changed the reply in 102, 94 and 102 of 108 ordered cases respectively. Donor accuracy repeats ordinary accuracy by construction because every donor occurs equally often and only the symbol and question reach the receiver.

Every failure lost the second attribute. Pair 22 sent 10 for all three worlds starting with 1. Its partner always supplied the middle value. A next test could reverse the order of the sender probes while preserving the game and check if collisions still spare the first attribute. Three runs cannot settle why.
