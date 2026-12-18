# How far can Pandora hear on her own?

"Research that, let's have it be self sufficient". Lab 290 on
29fe2013025df61ba4174b1eece6521cd393b015. Interpret this as a first
independent ear with explicit correction, no cloud, no installed recognition
model and no history import. Keep desktop speech for comparison and optional
spoken replies. Growth and Oppenheimer returned [the earlier roundtrip](0906-pandora-speech.md).
Lookup found no matching acoustic school. The catalog is the existing
meaning supplier. Never turn a prediction into permission.

Predict that matching the sequence of short spectra beats a static average
on reordered words, changes after a corrected association and survives
restart. Hold out speaking speed and a second synthetic voice. Test the
earlier fine flight confusion, negation, silence and an unrelated phrase.
If a wrong phrase wins, require transcript review even for a close match.
Synthetic examples only. This is a local tool outside every creature.
## Second prediction

The first eight David examples at rate 0 yielded 8/8 at rate +2,
3/8 for Zira at +2. Two David negatives became positives including
"do not show the first one". Retain this baseline. With a second speaker
and explicit rejection examples at rate 0, predict fewer false matches
at a fresh rate -1. Cross the two additions independently. No change
to the distance or thresholds. Check for loss of positive matches.

## Outcome

[Local trial](../../pandora/ear_trial.py), [matching](../../pandora/ear.py),
[opt-in bank](../../pandora/local_ear.py), [raw synthetic decisions](../../pandora/results/ear-synthetic.json),
[guide](../../pandora/SPEECH.md), [verification lead](../../debt/pool/2026-12-18-taught-acoustic-rejection-examples-reduce-false.md).

    python -B -S -m pandora.ear_trial
    python -B -S -m pandora speech --check
    python -B -S -m pandora growth check

David and Zira supply synthetic 16 kHz PCM in memory. The reader uses
25 ms frames every 20 ms, drops quiet frames, compares normalized log
power in 18 bands and aligns the sequences by dynamic time warping.
A best distance over .30 or gap under .035 abstains. Both thresholds,
the factor-two length bound and the .05 warp penalty are supplied.
No pretrained speech recognizer or language model on this path.
An empty bank and silence abstain. A pooled mean spectrum with the same
thresholds got 4/8 and 2/8 at rate +2 versus 8/8 and 3/8 with order.
The pooled control also changes the distance distribution. This does
not isolate timing alone. Desktop dictation again heard fine flight.

Fresh rate -1. Train one rate-0 example per phrase per enrolled voice.
Blocks are explicit reject examples for the same four unwanted phrases.
All arms use the same test clips. Counts are descriptive.

| Enrollments | David exact /8 | Zira exact /8 | False matches /8 |
|---|---:|---:|---:|
| David | 8 | 4 | 3 |
| David and blocks | 8 | 4 | 0 |
| Both | 8 | 8 | 6 |
| Both and blocks | 8 | 8 | 0 |

All 24 final decisions matched in a cold Python process with Python
socket, subprocess and ctypes activity blocked. The test did not block
networking system-wide. Additional exploratory wording produced no match
on six new negated clips. Both "what can we do" clips were accepted as
"what can I do". Neither a negation rule nor pronoun understanding follows.
These are repeated phrases, not independent samples of speakers.

14 growth tests passed, including explicit enrollment, reloading, changing
a label by stable ID, marking rejection, forgetting, cancelling and silence.
Started TeachEar.cmd with an empty temporary profile and typed /quit.
No microphone or speaker opened. The Windows input adapter still needs
a real trial. The local catalog supplies meaning, the user supplies labels
and confirmation, and optional Windows synthesis supplies the voice.
No personal profiles, scores, recordings or corrections in this evidence.
