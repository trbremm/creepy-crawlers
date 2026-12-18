# Which part is sparkling?

![Swap the eyes and wings without changing the words](transfer.png)

On the left the earlier reader gives the same answer twice. On the right
a small pupil trained on robot sentences connects each marking to its
part. In the lower sentence the closest noun to “circular” is “eyes”.
The wings are the intended target.

## A change in wording

![One repair and one failure](variation.png)

Practice with “its” and “those” helped with “both”. In the bottom row
both versions miss the links. The eyes should have been stars. The small
text under each request is the actual command sent to the same studio.

[Log, rerun and caveats](../../../log/2026-12-18/1059-escher-across-intervening-words.md) · [Word spans](spans.json) · [Earlier school](../inlets/README.md)

From the repository root with Python, Playwright, Edge and Node 22, try

```powershell
python -m escher.bird_reader --saved escher/bird/binding/varied-11.json --out my-bird.png "Draw a bird. Make both eyes near the wings sparkling and make both wings near the eyes circular."
```
