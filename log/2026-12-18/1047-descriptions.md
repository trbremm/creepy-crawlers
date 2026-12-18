# Digest English definitions into grounded requests

#300 starts at 46e17fdf. The owner asks Pandora to eat open natural
language descriptions. Growth found the dog school. Lookup found no
direct lesson. Oppenheimer suggested preserving order from the librarian.
Use the archive and noun reader from Genesis at 5f4d5663. Change the
source of meaning. Instead of the ontology pointers, read definition
text in animal senses. Preserve both the supporting phrase and sense.
Freeze puppy, kitten, foal, lamb as development failures. Expect at
least two correct species proxies. Hold back piglet, duckling, gosling,
calf and cub as a challenge. Expect ambiguity for calf and cub. Avoid
a wrong guess when a referenced animal is missing. Compare literal
lookup, no definition and wrong definition addresses. Test requests
without the animal name as well. Freeze these before reading glosses.

* A striped horse from Africa (zebra)
* A large animal with a trunk and tusks (elephant)
* A long neck and spots (giraffe)
* A bird that cannot fly and swims (penguin)

Score reference choice only. A catalog icon is a proxy. The previous
lesson failed on all four young prompts. Reuse its disconnected replay
gate if the new reading supplies the same source. No GPT in ingestion,
choice, practice or scoring. No new animal artwork claimed.

## After the strict run

All four development terms grounded. Piglet selected PIG. Duckling
and gosling reached the intended species, both absent from this catalog.
Calf and cub stopped. No exact intersection for any paraphrase.
Try a separate, advisory text search. Freeze word overlap versus
rarity-weighted retrieval with and without directed adjacent words.
Score the rank of the target among all animal senses, no catalog filter.
Measure top one and top five on the original descriptions and on these
fresh ones. A suggestion must never start teaching.

* A black and white bear that eats bamboo (giant panda)
* A slow animal that carries a shell (snail)
* A flying mammal that comes out at night (bat)
* A sea mammal with flippers and tusks (walrus)
* A tall flightless bird with long legs (ostrich)
* A desert animal with a hump (camel)

Expect some top five hits, no assured benefit from adjacent pairs.
Swap two modifiers in a synthetic two-description control with equal
word counts. Expect order-aware retrieval to separate them.

## Results and decisions

[Run and inspect](../../escher/descriptions/README.md). WordNet 3.0
animal senses, 7509 with their text, agreed with the pinned ZIP and
its license. No hierarchy pointers. The hand-supplied English pattern
matched 22 definitions. Existing visual vocabulary determines which
meanings can reach the school.

The developmental 4/4 fell to 0/4 with no definitions, direct name
matching or rotating the 22 definitions among their addresses. Three
of the rotated choices were wrong and one abstained. The five further
words yielded three correct species, one available reference and
two unresolved categories. No incorrect species on this small check.

In two separate full runs puppy reproduced the dog pupil, scores and
PNG exactly. One called the dictionary directly. In the other, both
local hive replies were NONE and the dictionary rescued the request.
See puppy.json, live.json and replay.json in escher/descriptions. This
also exposes loss of age. The word and relation survive in the receipt
but only the species reaches the reference. No new puppy drawing.

Strict search missed all four original descriptions. In the six new
descriptions raw overlap found 2 first and 2 in five, rarity weighting
1 first and 3 in five, adjacency 0 first and 3 in five. The top-five
gain did not carry to first place. For long neck and spots, heron
ranked first and giraffe fifth with adjacency. A synthetic swap of
circular eyes and sparkling wings separated by ordered pairs alone.
That is preprocessing. It says nothing about a pupil learning a binding.

Keep search advisory. Preserve the source and query spans for each
candidate. Test whether a reader can use one additional observation
to separate plausible animals before mapping a description to a visual
reference. Age needs a distinct observable intervention downstream.

Codex-assisted tooling, design and coordination. Local runtime only.
20 growth, five description and five school checks passed. The two
experiments have different acceptance tests, so no trend claim.
