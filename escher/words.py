"""Single-word demonstrations. No experiment IDs, phrases or pictures in practice."""
import random
import re

PENS = [
    "skip sphere pillbug fly arm bug walker spider fish kraken hopper pair".split(),
    "skip beacon lamp shelter fruit moth web pond mirror paper thumper lamps logs pit ball".split(),
    "skip roll glow curl chase avoid push spin swim tug leap call listen sweep retreat bend".split(),
]
# Each line demonstrates a pen on isolated vocabulary, including distractors.
SAMPLES = """
sphere bolt frankenbolt ball robot
pillbug pillbug
fly fly wings
arm tentacle
bug bug bugs critters
walker walker
spider spider spinner
fish fish
kraken kraken
pair balls
hopper grasshopper
beacon beacon
lamp lamp
shelter shelter
fruit fruit
moth moth
web web
pond pond
mirror mirror
paper sentences sentence
thumper thumper
lamps lamps
logs wood
pit pits
ball drifts
roll rolling roll
glow brighter flash
curl curls
chase drop follows
avoid away
push pushes
spin lays
swim still
tug pull
leap jump
call tell
listen rhythm listens
sweep swept
retreat backwards
bend bending bend
skip change parts trained watch two small brain body memory see one
"""
LEX = {}
for row in SAMPLES.strip().splitlines():
    pen, *words = row.split()
    for word in words:
        assert word not in LEX
        LEX[word] = pen
WORDS = sorted(LEX)
assert len(WORDS) <= 64


def cells(word):
    i = WORDS.index(word)
    return [(i % 16, 3*(i//16)+j) for j in range(3)]


def read(text):
    return [c for w in re.findall("[a-z]+", text.lower()) if w in LEX for c in cells(w)]


def lessons(seed):
    rng = random.Random(seed)
    trials = [(x,y,pens.index(LEX[w]) if LEX[w] in pens else 0)
              for w in WORDS for (x,y),pens in zip(cells(w),PENS)]
    return [t for _ in range(21) for t in rng.sample(trials,len(trials))]
