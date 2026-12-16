## 2026-12-14 12:30 — Project Ego prices selective Mirror review


At 518229e2 with local changes, solo. Borrow energy-dial-002-result. Price the same errors at 1, 2 and 8 checks each. Count one deeper audit per site per scene. A replay audit checks both variants against the exact reads, a volume audit examines the comparator on fixed reads. Screening assumes both variants and volume outputs already available. Compare no audit, both sites, action disagreement, read disagreement. Expect read disagreement to find more faulty scenes or tie at equal cost. A shared error may be invisible. Force a common wrong pair and separately flip one volume action on a clean scene. Stop at these and eight known scenes. No fresh model runs. Use selective routing only where cheaper than both extremes. Unmeasured ports need an explicit reason for review.

Run python -B -S -m pandora.ego_study. Fixed inputs, no seeds. Costs are checks plus price times missed faulty sites. The reader-only baseline was added after the initial comparison to isolate the cost of checking the other site.

| Strategy | Checks | Misses | Cost at 1 / 2 / 8 |
|---|---:|---:|---|
| None | 0 | 5 | 5 / 10 / 40 |
| Action or read disagreement | 3 | 2 | 5 / 7 / 19 |
| Every reader pair | 8 | 0 | 8 / 8 / 8 |
| Both sites | 16 | 0 | 16 / 16 / 16 |

Tie as predicted. Both cues flagged 000, 010, 111. Both missed 011 and 110. On 101 changing the volume action alone flagged only the comparator. Complementing both pairs kept actions fixed and hid the fault. The known cases give a 2/5 miss rate under agreement. Ego defers ties, checks disagreement above 1 and adds agreement above 2.5. Measured totals 5, 7, 8 on this same set. The eight-scene baseline sees all labels for scoring. The deployed screen withholds the reference until selected. No generalization or runtime savings claim.

pandora/ego.py supplies the policy. levels.py separates the reference. CLI, language, registry and reflection expose it. Test with python -B -S -m unittest pandora.test_pandora mirror.test_review. The first run encountered a concurrent missing pandora.freud import. Once the module appeared all 11 passed including the forbidden reference call on deferral. Repeated the study with the same totals. Reopen for changed readers, screening costs or independent cases.
