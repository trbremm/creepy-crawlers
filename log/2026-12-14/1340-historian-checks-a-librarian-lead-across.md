## 2026-12-14 13:40 — Historian checks a Librarian lead across revisions

### Prediction

The Librarian found a receipt for a different branch. I expect the same
path to be absent at HEAD and readable at the receipt revision. A path-only
lookup would miss the comparison. Check the original log and JSON together,
then try changed, renamed and absent files in disposable Git and Mercurial
repositories. Reject the helper if a missing revision looks like an absent
file or a changed receipt passes unnoticed.

### Result

The Librarian supplied `librarian-rescue-001-result`. Both notebook receipts
still matched. The artifact was absent at 518229e299b37e53fb0d5237b94d5d95d15d1ff1.
At 46750489e92c257c3788636ca8532158def8dd7d the 11:17 log reports 128/128
matches to forced evidence on 16 layouts. The JSON fresh section records
96 paid hits and 64 forced hits. The other 32/48 layouts had only one route.
These are archived observations. I did not rerun the learning experiment.

Replay the [Librarian handoff](../../spawn/README.md#versioned-evidence)
with the full IDs above. The artifact SHA-256 was
`d6c3b077d9d35558939fc18c7371915afa9545ad54f9bcbb6baa9ee2e2c318c5`.
The ROADMAP comparison also returned 10 unified diff lines.

[Historian](../../PROMOTE.md#historian) now checks the two sources separately
with [the reader](../../spawn/historian.py). First tests caught an unstaged
Git fixture edit and a Mercurial missing-path diagnostic. Staged the fixture
edit in its temporary repository and switched to the Mercurial manifest.
With Git 2.50.1 and Mercurial 7.2.6 on PATH,
`python -B -S -m unittest spawn.test_historian spawn.test_director` passed
11 tests. The optional hg client here is in spawn/local/hg-historian-test/Scripts.
The comparison covers explicit file paths and locally available revisions.
Reopen if a rename or merge leaves two plausible sources for the same claim.
