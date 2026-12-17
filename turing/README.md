# Turing's one-question bench

From the repository root with Python and Node 22, try a frozen pupil.

~~~powershell
python -m pandora.turing_school --peak 8 --side 1
python -m pandora.turing_school --peak 8 --side 0
python -m pandora.turing_school --cut swap
python -m pandora.turing_school --cut forget
~~~

Each specimen offers two balanced words with peak depths one apart.
Change the deep socket with --side. The pupil chooses one word before it
sees any answers. The rig plays that word twice, once before and once
after restoring a missing close transition where possible. One paired
query costs the entire budget. No parser weights are trained by the rig.

| Specimen | Deep word | What the report means in this family |
| --- | --- | --- |
| cap | fail, fail | consistent with too little counter space |
| gap | fail, pass | restoring the transition helped |
| clear | pass, pass | no failure exposed |
| stuck | fail, fail | outside school, fools the pupil |

All shallow words pass twice. A report of insufficient evidence is sensible
there but scores no discovery if a deeper query would have found the fault.
The fourth row is deliberately excluded from the three-family score.
The first and fourth rows give exactly the same observations under either
choice. A probe that logs the first rejecting symbol would separate them.

## Reproduce

~~~powershell
python -m pandora verify turing/school
python -m pandora grow "Tell Turing and Gauss to grow their local versions through Pandora, each with his own genome, volumetric brain and school." --body Lab --test turing_school --out ../turing-fresh
python -m pandora verify ../turing-fresh
python -m unittest pandora.test_turing_school pandora.test_routes pandora.test_anatomy
~~~

Use a fresh output directory for each growth. The request names both
specialists. This route owns Turing alone. Each seed file contains its
Mendel card, frozen contacts, restart digest, confusion matrices, first
training trial and sample field traces. Rows are expected categories,
columns are reports in request.json order. See [measurements](../log/2026-12-17/2124-turing-school.md).
