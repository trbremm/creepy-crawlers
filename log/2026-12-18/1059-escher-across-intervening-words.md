## 2026-12-18 10:59 — Escher across intervening words


Owner request “Next frontier, let's teach Escher relationships between words that aren't adjacent. Collaborate with Oppenheimer and Chomsky.”

Prediction at 9061b0f7. L209 and L33 checked. The 1048 handoff preserves
adjacent pairs. Oppenheimer's a48e1eb9 showed preprocessing separated
a swap but ranking failed on longer descriptions. Reuse the saved
Escher readers and contrast mesh. Offer every candidate occurrence,
withhold object identity from the new pupil. Train on robot links,
score swapped bird descriptions. Chomsky proposed the nearer competing
noun and both modifier directions. Oppenheimer proposed opposite schools,
a frozen sibling, exchanged weights and span records. I predict nearest
will lose postposed cases and expect difficulty with unfamiliar connectors.
Exact targets, full studio instructions and old responses are separate.

## Result

[Two comparisons](../../escher/bird/binding/README.md). Codex designed
the school using the two independent thread recommendations above.
No model in practice or inference. These are isolated part tests.
The robot teacher supplies two token links per sentence, including
which occurrence when nouns repeat. The pupil sees neither the drawing
nor the correct links at test. A supplied index enumerates all occurrence
pairs for existing mark addresses ending in eyes or wings. A separate
Mendel contrast mesh (25 sites on the input face, six input ticks,
three output ticks) receives direction and words between each pair.
In the expanded school it can also sense the two words immediately
before the candidate noun. At most 25 cues selected by practice frequency.
Only motor 1 connects a pair. The old reader receives the union of accepted
addresses plus its other original cues. Repeated occurrences collapse at
this boundary. No closest-word fallback. The old reader and studio stay fixed.
Node runs disconnected. We reload the checkpoint and compare the plans.

Pilot trained also on irrelevant pairs such as robot with. Its empty
interval could contradict a positive example. Restricting practice to
the same bank as inference still failed on beside. Pilot and aligned
reports retain their different panels. Expanded practice added short,
postposed, coordinated and alternate connector robot sentences alongside
the context cue. These changes are confounded. Training used ring and star.
The existing bird reader already knew circular and sparkling from robots.

Three seeds 11, 29 and 47. Ten frames with four permutations each.
Each score requires both links and no extra links, or a full matching
studio instruction, respectively. Repeated templates are correlated.

| Expanded panel | Exact occurrence sets /120 | Instructions /120 |
|---|---:|---:|
| Adjacent | 12 | 66 |
| Nearest | 24 | 53 |
| Frozen sibling | 0 | 39 |
| Split or muted separately | 0 | 60 |
| Expanded | 120 | 120 |
| Opposite attachment convention against its own targets | 80 | 100 |

The opposite school attaches to the second noun when a distractor is
present. Exchanging only the new weights reproduced that school's full
outputs and link decisions, including its misses, on identical packets.
The comparison concerns vocabulary and learned links, not general syntax.
On the eight additional fronted cases per seed, both nearest and expanded
scored 24/24 links. Earlier output strings retained 126/126 across seeds.

On a shorter request, changing “the” to “both” lost every link. Adding
robot examples using its and those (and reselecting cues with the same
frequency rule) raised exact links on the 76-request panel per seed from
180/228 to 216/228. Instructions moved from 204 to 222. The varied pupil
preserved the earlier 126 responses. All twelve relative-clause cases
failed exact links, yet six gave the expected plan. No human recognition
test. No detection of its own failure. A split can leave a constant
positive bias. The first seam test incorrectly expected silence, observed
all 64 candidates accepted on varied seed 11, and now checks loss of
discrimination and wrong link count. Muting rejected all 64.

## Replay

From the repository root with Python, Node 22, Playwright and Edge.
The first two report.json outputs were kept as pilot.json and aligned.json.
Main evidence is under escher/bird/binding. The pictures use the saved
seed 11 readers. Stage comparisons are development probes.

```powershell
python -m pandora.escher_binding --stage pilot --out run-pilot
python -m pandora.escher_binding --stage aligned --out run-aligned
python -m pandora.escher_binding --out run
python -m pandora.escher_fronted --folder run
python -m pandora.escher_variation --folder run
python -m escher.bird_reader --before escher/bird/inlets/11-0.json --saved run/11.json --labels "Adjacent reader" "After robot lessons" --out run/transfer.png "Draw a bird. Make the eyes near the wings circular and make the wings near the eyes sparkling." "Draw a bird. Make the wings near the eyes circular and make the eyes near the wings sparkling."
python -m escher.bird_reader --before run/11.json --saved run/varied-11.json --labels "First lesson" "Varied wording" --out run/variation.png "Draw a bird. Make both eyes near the wings sparkling and make both wings near the eyes circular." "Draw a bird with eyes that are sparkling and wings that are circular."
python -m unittest pandora.test_escher_binding pandora.test_escher_inlets pandora.test_escher_requests pandora.test_escher_vision
```
