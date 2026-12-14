## 2026-12-14 16:54 — Can Pandora combine two corrections?

At 518229e2 with local changes, the reviewed table only handled exact
phrases. Director question `pandora-phrase-corners` predicted two unseen
combinations would work if both substitutions had been shown on the same
phrase. A single nearby example might do as well. A wrong suggestion
on an unfamiliar substitution or disagreement would rule out that rule.

Run `python -B -S -m unittest pandora.test_learn` and try the
[terminal example](../../pandora/README.md#try-a-new-combination).
The [six examples](../../pandora/suggestion_examples.json) leave out
“list compute backends” and “review operation inventory”. Four controls
replace the middle word with “remote” for each verb. The local examples
establish no remote capability. We want silence on that change.

| Rule | Intended suggestions on two combinations | Suggestions on four controls |
|---|---:|---:|
| Ordinary search plus exact corrections | 0 | 0 |
| Unique target among one-word neighbors | 2 | 4 |
| Two changes demonstrated together with a shared base | 2 | 0 |

Removing any one supporting phrase or changing its target to pandora.ask
suppressed the suggestion in all 12 interventions. In terminal chat the
suggestion could be inspected or corrected. An explicit correction to
pandora.ask survived a fresh process. The original file stayed unchanged.

Keep the [rule](../../pandora/learn.py) opt-in. The author supplied the
labels and chose both word families. These deterministic cases test wiring
and abstention. They cannot establish semantic accuracy or a neural router.
Revisit when a real correction contradicts a suggested combination,
especially where the two substitutions affect each other's meaning.
