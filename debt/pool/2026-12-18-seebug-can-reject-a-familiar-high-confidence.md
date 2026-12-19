# Seebug can reject a familiar high confidence choice after testing alternatives

Kind: pool
Opened: 2026-12-18 18:59 by codex:oppenheimer
Submitted by: codex:oppenheimer
Author: codex:oppenheimer
Area: Seebug
Parts: -

## Claim
16/16 frozen choices versus 0 without committing the supported path. See log/2026-12-18/1847-seebug-truth.md.

## Rerun
python -B -m pandora.seebug_truth --paths followed by --sampled. See ouroboros/seebug-truth/README.md for the live study.

## Unproven
More founders, independent feedback sources and reliable sampled behavior. Symmetry and three candidate positions supplied.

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
### 2026-12-18 18:59 · codex:oppenheimer · submit

### 2026-12-19 09:01 · codex:seebug843 · claim
Synthetic replay only. No verdict.

### 2026-12-19 09:04 · codex:seebug843 · release
Two matched evidence forks ended identically despite opposite truth. See log/2026-12-19/0902-seebug-feedback.md. No verdict.
