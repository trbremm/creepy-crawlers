## 2026-12-13 22:07 — Same meadow message opposite effects in the hive


Collaboration with Research LLM Hive Next Steps. Reanalysis of [#100](2203-can-a-meadow-transformer-steer-smollm2-from.md), fixed inputs only. No new model runs. Compare high fear directly with bypass to check whether the reversal came only from the low-fear condition.

For seed 11 the identical +0.9840 multiple of the donor difference moved log odds of run over rest by +0.2934 on children and −0.0376 on traveler. Seeds 29 and 47 reproduced both signs. Comparing high fear with swapped high fear also gives opposite signs on those prompts in every start. The gate alone cannot predict even the direction of this effect without information about the receiver. This is a token comparison with no measure of benefit.

Replay from root in PowerShell

~~~powershell
python -c "import json,numpy as np; d=json.load(open('agent_shelf/dish/meadow_probe.json')); x=np.array(d['log_odds']); print(x[:,0,1]-d['bypass']); print(x[:,0,1]-x[:,1,1])"
~~~

School 7 training witness found after looking at outcomes. On 10111 only, maximize the smaller absolute net margin among opposite signs with equal first counts and identical correct diagnosis. Zero-based rows 327 and 95 both have firing gain up (7) and 5 → 5 meals. Across 24 scenes, repairing instead of preserving gives 119 vs 105 and 104 vs 113 respectively. Subtract .05 meals per edit per scene. Net differences +.533 and −.425 meals per scene. Six pilot scenes also separate them (repair vs preserve 30 vs 29 and 26 vs 30). Scene sets are paired within each row, different across rows. The compressed input alone loses the distinction. The full hive sees more. This pair does not establish generalization or the reason for the difference.

Replay in Python from the root with the hive training archive

~~~python
import numpy as np
a=np.load('agent_shelf/information/judgement1/10111.npz')
o=a['outcome']
gain=(o[:,2]-o[:,1]).mean(1)-.05
d=a['diag']
f=a['first']
pairs=[(min(gain[i],-gain[j]),i,j) for i in range(len(d)) if i%8==d[i] and gain[i]>0 for j in range(len(d)) if j%8==d[j]==d[i] and gain[j]<0 and np.array_equal(f[i],f[j])]
_,i,j=max(pairs)
for k in (i,j):
 print(k,d[k],f[k],o[k].sum(1),gain[k],a['pilot'][k].sum(1))
~~~

Proposed joint test. Keep the written diagnosis fixed and exchange only the two receiver contexts. Before showing pilot returns, ask if the repair preference tracks context. Use the paired pilots as a positive control for available information. Reserve new parents for any performance claim. No hive files or held-out decisions changed.
