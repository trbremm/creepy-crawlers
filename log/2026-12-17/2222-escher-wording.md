## 2026-12-17 22:22 — Escher wording

PR #701 at 666f5394 failed the [scene comparison](2008-escher-scenes.md)
after regenerating the site. This is a diagnosis after observing a failure.
L33, lookup and Oppenheimer suggested keeping the exam fixed. Compare the
twenty title and blurb strings with dd2dbc67. Only Chatter changed.
The old text contains tell and the new one uses share. If the verb carries
the action, changing only that token should move the action both ways.

Run `python -B -m unittest pandora.test_escher_scenes` and
`python -m pandora.escher_scenes --registry docs/pages.json --out ../fresh-scenes`.
The original twenty inputs in escher/scene_inputs.json match the original
exam text in escher/scenes/report.json. The second command grades whatever
the registry says now. Keep that output separate.

Seeds 11, 29 and 47 each got 17/20 on the original and 16/20 on the
integrated registry. Frozen and split controls stayed at zero, with 4/4
paired edits intact. Each saved pupil returned pair skip call for the old
copy and pair skip skip for the new copy. Swapping just tell and share
in each sentence reversed that action. The swap makes awkward sentences
on purpose. The reader supplies addresses for tell and ignores share.
This measures dependence on a known word in fixed text. No language
understanding claim. Keep the new site copy and both results visible.
