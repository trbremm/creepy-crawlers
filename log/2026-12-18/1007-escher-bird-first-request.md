## 2026-12-18 10:07 - Escher bird first request

codex:escher, b4b0472c. Owner wants a first proof of concept with the
description below the image. No schooling or hand supplied anatomy.
L209 and the Oppenheimer stroke lead suggest separating request, translation
and actual pixels. Local Pandora intake already returned a triangle and
circle. Expect the direct studio to reject bird and the supplied translation
to lose anatomy. Reuse the unchanged sketch form and check the response
before showing any image. Never show the startup plate as a new drawing.

## Result

Direct request rejected the word bird. The local text-only Pandora
translator returned "Draw a red triangle. Draw a blue circle at the tip."
The unchanged studio rendered those shapes. The translator's empty
missing list checks counts and sides only. It missed the loss of the noun.
No bird anatomy supplied. No claim for recognition or volumetric drawing.
See [captioned plate](../../escher/bird/captioned.png) and raw paper beside it.

Run python -m escher.bird_poc --out bird-replay with Playwright and Edge.
The default uses the first recorded draft. Add --live for another local
translation with the installed dish. The original intake was a separate
call to pandora.escher_hive.locate then intake with the prompt and no
answers. The local model only translated. The displayed captions are
outside the unmodified studio canvas.
