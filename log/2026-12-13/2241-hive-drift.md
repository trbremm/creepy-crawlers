## 2026-12-13 22:41 — Can silent mutations discover questioning going forward?

#108 hive-drift. Manager coordinates. Owner asks whether the four hidden
edits in [#105](2232-hive-text-body.md) could accumulate without knowledge
of the solution. Predict some genuine discoveries from always-open seed 47
with transcript-neutral inheritance and none with strict ascent. A rival is
that only changes in behaviour that cancel in the score permit exploration.
Blind evolution adviser (problem alone) and project adviser (#105) both
predict silent rescue. After objections, reset the dormant codons at first
improvement and retest that mutation. A surviving improvement or no extra
discoveries weakens the mechanism. Score the exact dialogue on all eight
possible replies, separately from any question and net held-out score.

Treasurer suggested matched attempts including rejections, first lineage,
and a retrospective breakdown by reachability. 8192 walks from #47 and 32
per genome, 512 attempts each. Same uniformly drawn one of 16 substitutions
by position and modular increment across policies. Accept strict gains,
also exact transcript ties, or all score ties. Record 16/64/128/512.
Freeze walks before scoring success or inspecting paths. No population,
restarts, crossover or rewards from test names. Stop at this comparison.

### The forward result

[Code](../../agent_shelf/information/drift.py) · [Counts](../../agent_shelf/information/drift.json) · [Lineages](../../agent_shelf/information/drift_paths.json) · [Direct leap and exit audit](../../agent_shelf/information/drift_audit.json)

Each child replaces its parent only under the chosen rule. The fitness cache
uses #105's 384 training cases, accuracy less .05 per question. No read of
dialogue.json, ranking, route or stopping on success. A common NumPy stream
10847 draws a codon and nonzero cyclic increment uniformly over the 16
substitutions. Transcript equality checks ordered requests, replies and
terminal action for every binary triple. A complete discovery asks index,
asks the indicated report and acts on it on all eight triples. Scored
afterward, this is the unique training optimum, so hits persist.
All walks replay archived Smol answers with externally assigned roles.

| From 1400000, 8192 walks per rule | 16 | 64 | 128 | 512 | Mean held-out net at 512 |
|---|---:|---:|---:|---:|---:|
| Strict | 0 | 0 | 0 | 0 | .5000 |
| Also silent | 32 | 271 | 505 | 728 | .6032 |
| Also any equal score | 35 | 261 | 375 | 398 | .6005 |

Both drift arms ended asking in all 8192. Only 24 silent and 18 unrestricted
tie walks reached the optimum on the first improvement. In all 728 silent
successes, applying just that first improving edit to the ancestral genome
lost the improvement. The shared prediction survived. Both advisers
restrict the result to this setup. #105's winner still answers 588/768
held-out cases correctly, net .665625. These are repeated random searches
of one landscape, not independent language tests.

First silent success by zero-based walk number, 15. Eight silent edits
before proposal 10. Ask index, then left on 0, close on 1, net .6734375.
Undo hidden preparation and the same root edit earns .4234375. After 13
more silent edits, proposal 84 activates the right question, net .884375.
First direct success, walk 1995. Eight silent edits wander from 1400000
to 1340101, four net changed sites. Proposal 13 turns on 2340101.
It found exactly the four dormant changes without looking at the solution.

| All starts, 32 per genome at 512 | Strict | Silent | Any tie |
|---|---:|---:|---:|
| 213 strictly reachable incl. winner | 1096 | 1399 | 681 |
| 1659 requiring ties | 0 | 5178 | 2499 |
| 128 blocked | 0 | 0 | 0 |
| Excluding 32 already solved, out of 63968 | 1064 | 6545 | 3148 |

Post hoc reachability 213/1805/1872. More accessible starts did not mean
more actual discoveries. Treasurer approved one descriptive audit of the
unchanged walks. First departure from always-open was always-close in
6027 unrestricted walks (301 hits), an improving question in 2165 (97 hits),
never a tied question or no departure. Both groups had low hit rates.
This does not isolate a cause. Save that negative result. Next compare
allowing behavioural ties only before vs only after the first improvement.
No further search. The audit replay left both original files byte-identical.

Replay from root with Python and NumPy

~~~powershell
python -B agent_shelf/information/drift.py
node -e "console.log(require('./agent_shelf/information/drift_audit.json').direct.steps.map(s=>[s.t,s.genome.join(''),s.net]))"
~~~

About three minutes including two advisers and Treasurer. Two local CPU
passes of about five seconds each. Token use unavailable, no matched credit.
Outstanding 2614784 cached, 38057 uncached, 12612 output, none cleared.
