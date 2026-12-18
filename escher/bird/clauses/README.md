# Which eyes were we talking about?

![Two nested requests with the same words](pair.png)

Read just the first “eyes that … are …” in each request. In the first
picture the eyes should sparkle. The word “circular” belongs to the wings
inside the comparison. In the second picture the words trade places.

![Previous reader beside the stack reader](return.png)

The earlier reader lost the link even in the short request. The new pupil
stores the unfinished phrase, reads the comparison and returns to the
earlier word. The smaller text shows what reached the studio. Wing markings
are still the two rows on the body.

## Try changing one word

Use Python, Node 22, Playwright and Edge in the repository root.

```powershell
python -m escher.bird_reader --saved escher/bird/clauses/11.json --out my-bird.png "Draw a bird with eyes that, unlike the wings that are circular, are sparkling and wings that are circular."
```

This separate checkpoint understands a small practice grammar. Use
“eyes” and “wings” with “that are circular” or “that are sparkling”.
Between “that” and “are” you can insert “unlike the” and another
description, including one with a comparison of its own. Punctuation is
ignored. The reader records which part a comparison describes. It does
not check whether the comparison makes sense in the world.

[Measured results and replay](../../../log/2026-12-18/1114-escher-returns-from-nested-relative-clauses.md) · [Earlier reader](../binding/README.md) · [Trace for seed 11](trace.json)
