# DaVinci builds existing toy bodies

Prediction on fa20ccd6. Lookup for drawing genome renderer was empty. Looking up bodygen and following its checks led to BodyGen, BodyDraw and Pyro. Reuse those, including the hand bodies as controls. I expect the pond's eight joints and the lab's twelve to reproduce the original paths under identical bends. A shifted hip or a drawn spine off the solver's centreline would reject the retrofit. Change the piece length alone and both views should move together.

## What ran

- node bodygen/davinci.cjs compared eight and twelve joints, plain and mirrored axes and 0.25 and 0.35 piece lengths over 100 commands each. Identical world points, maximum drawn error 5.86e-14 pixels. Seven shell marks matched the garden offsets. Bad dimensions, zero segments and a short bend port were rejected.
- node bodygen/check.cjs matched the original fish in six feeding runs and the original walker over 200 fixed commands. These are geometry and regression checks. No new behaviour or learning is claimed.
- Open docs/water/index.html locally and change the eye mix. In docs/pillbug/index.html choose Near. In docs/bodygen/index.html increase Pieces once, mirror the joints and switch to the pillbug. Chrome drew all three without page errors and the lab reported 13 joints with axis -1. The lab bug still swings scripted legs. The live garden retains its existing curl and leg artwork.
- python bodygen/build_page.py --check and python docs/tools/site.py check passed. The pond template predates shell edits in the delivered page. A full rebuild also changed unrelated embedded code, so the same fish edit was applied to both copies while preserving those differences.
