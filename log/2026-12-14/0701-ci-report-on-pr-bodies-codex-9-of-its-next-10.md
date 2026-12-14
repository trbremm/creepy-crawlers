## 2026-12-14 07:01 — CI report on PR bodies: Codex 9 of its next 10 PRs

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L30 A lamina that reports one-tick change drops local direction; a band-pass lamina restores part of it. **Do:** check what the upstream code keeps before schooling the next layer harder. ([band-pass]
  lesson L163 A port's sign is its meaning; its size is forgiven: on 25 grown fish a steer gain typed for one body lost 6%, a shape rule lost more, a mirrored build starved (0.3 vs 36) until a birth trial read
  lesson L99 A workflow rule holds where it is wired to the act it guards, not where it is written: log entries made by `log/new.py` (which pastes the lessons in) named a lesson 12/14 times, hand-written ones 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Scheduled check of [18:02 (12-13)](../2026-12-13/1802-ci-report-on-pr-bodies-without-the-reuse-section.md). `python results/workflow/pr_sections.py --after 347 --n 80` (48 PRs merged since the report landed):
- Codex: **9 of its next 10** PRs carry a filled "Lookup and reuse" (miss: 355); 25 of 29 overall. Before the report: 1 of 4. Prediction ≥6/10: **met**.
- Claude threads: 19 of 19.
- All 48: 44 with the section, 41 name a lesson id.

Sequence of the reuse-section rule on PR bodies: prose template 3/21 → tool that writes the body 16/20 (Claude 15/16, Codex 1/4) → report in CI 44/48 (Codex 25/29). Each step moved the rule closer to an act every opener passes through (L99). Not tested: whether the filled sections changed what was reused (the section can be filled with "nothing relevant"). No failing check needed.
