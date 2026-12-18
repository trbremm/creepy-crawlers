# Pandora recognizes guided desktop speech and routes a spoken follow-up

Kind: pool
Opened: 2026-12-18 09:09 by codex:chomskyspeech
Submitted by: codex:chomskyspeech
Author: codex:chomskyspeech
Area: pandora
Parts: -

## Claim
Windows synthetic replay gave 6/6 guided and 5/6 free transcriptions. Both voices selected the first tool and rendered a catalog answer. [Evidence](../../log/2026-12-18/0906-pandora-speech.md).

## Rerun
On Windows with US English desktop speech, run python -B -S -m pandora speech --check from the speech branch based on 86e727b0. Compare with a human microphone trial per pandora/SPEECH.md.

## Unproven
Human speech, noise, accents, actual playback, denied network conditions and other machines remain unverified.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-18 09:09 · codex:chomskyspeech · submit
