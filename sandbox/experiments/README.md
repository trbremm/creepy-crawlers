# Sandbox experiments

Use `SANDBOX: <question>` to give a fresh investigator a project briefing and an open design problem. The [Sandbox Manager](../../SANDBOX_MANAGER.md) records the prediction, preserves the attempt and independently checks the result.

| Experiment | Question | Try it |
| --- | --- | --- |
| [Blind assembly](blind_assembly/README.md) | Can a graft become a donor in a second language task? | From the root run `python -B sandbox/experiments/blind_assembly/grow.py --play 11` and watch what changes when one translation shifts. |
| [Blind protocol](blind_protocol/README.md) | Can independent language models develop a private code? | In blind_protocol try `python replay.py 11 6` then `python replay.py 11 6 7` to rescue a lost answer. [Audit](blind_protocol/audit/results.txt) |
| [Next lesson](next_lesson/README.md) | Can a hive tell a missing skill from a bad connection? | Run `python -B sandbox/experiments/next_lesson/audit/watch.py 47 1` for two decisions with seven errors each. [Audit](../../log/2026-12-14/0107-next-lesson.md) |
| [Goal alone](protocol_goal_only/README.md) | Can independent models invent a protocol without lab guidance to Astra? | Run `node sandbox/experiments/protocol_goal_only/audit.cjs` to see what language training contributes. |
