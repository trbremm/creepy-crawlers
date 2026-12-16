# December 16 integration

The two parents of `ed339217df5901d633af3f27299ec21aedebbb3c` are complete, independently recoverable snapshots.

| Source | Commit |
|---|---|
| Local research including Resonant Volume | `3980c584b3a331dd1adee6ff0fe5ffb6280ad646` |
| Fetched main | `8f3d5b050a587883e5199ca4e31313b2be1555f5` |

The merge includes every path from either parent. Each one-sided addition or edit kept its blob unchanged. [Overlap](overlap.csv) lists the 447 paths with distinct changes on both sides relative to `518229e2`. Of these, 427 generated conflicts. The resolution column identifies the active bytes at the merge, including automatic merges. A single implementation cannot expose every variant. Compare both inputs before drawing conclusions about older experiments.

Use the remote compiler, workflows and site registry as the integration baseline. The local lab supplies the Horizon research, interactive material experiments and Pandora extensions. The combined hardware host retains the passive listener, power checks and both pulse option spellings. Hardware checks here use fixtures.

From a full clone, compare a particular file or export an original without changing the working tree. Choose fresh output filenames.

~~~sh
git diff 3980c584 8f3d5b05 -- sphero/hardware.py
git archive --format=zip -o local-lab.zip 3980c584
git archive --format=zip -o remote-lab.zip 8f3d5b05
~~~

[Locations](locations.csv) maps subsequent notebook and result moves. The prefix 0000 marks imported entries with no recorded time. The original filenames and recorded receipts remain available through the merge commit. The website registry and references were updated after that snapshot.
