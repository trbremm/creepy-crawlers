"""Evaluation only. No expected names enter the reader or school."""
import json
from .descriptions import HOME, Reader, young, NAMES

CASES = {
    "development": dict(puppy="dog", kitten="cat", foal="horse", lamb="sheep"),
    "challenge": dict(piglet="pig", duckling="duck", gosling="goose", calf=None, cub=None),
    "paraphrase": {
        "A striped horse from Africa": "zebra",
        "A large animal with a trunk and tusks": "elephant",
        "A long neck and spots": "giraffe",
        "A bird that cannot fly and swims": "penguin",
    },
}


def study():
    rows = json.loads((HOME/"animals.json").read_bytes())
    original = Reader(rows)
    blank = Reader([[sid,names,""] for sid,names,_ in rows])
    shifted = [r[2] for r in rows if young(r[2])]
    wrong = iter(shifted[1:]+shifted[:1])
    rotated = Reader([[sid,names,next(wrong) if young(text) else text] for sid,names,text in rows])
    results, scores = {}, {}
    for group, cases in CASES.items():
        trials = []
        for word, expected in cases.items():
            reply = original.read(word)
            trials.append(dict(**reply, expected=expected, available=(expected or "").upper() in NAMES,
                               literal=word.upper() if word.upper() in NAMES else "NONE",
                               blank=blank.read(word)["choice"], rotated=rotated.read(word)["choice"]))
        results[group] = trials
        scores[group] = {k:sum(r["expected"] is not None and r[k] == r["expected"].upper()
                               for r in trials) for k in ("literal","blank","rotated","choice")}
        scores[group]["species"] = sum(r["expected"] is not None and r["species"] == r["expected"]
                                       for r in trials)
        scores[group]["abstained"] = sum(r["choice"] == "NONE" for r in trials)
    return dict(scores=scores, trials=results, retrieval=retrieval(original))


def retrieval(reader):
    from .description_search import Search
    index = Search(reader)
    fresh = {
        "A black and white bear that eats bamboo": "giant panda",
        "A slow animal that carries a shell": "snail",
        "A flying mammal that comes out at night": "bat",
        "A sea mammal with flippers and tusks": "walrus",
        "A tall flightless bird with long legs": "ostrich",
        "A desert animal with a hump": "camel",
    }
    out = {}
    for group, items in (("development", CASES["paraphrase"]), ("fresh", fresh)):
        out[group] = {}
        for query, answer in items.items():
            ranks = {}
            for method in ("overlap", "rare", "pairs"):
                ids = index.rank(query, method)
                ranks[method] = next((i for i,sid in enumerate(ids,1)
                                      if answer in reader.rows[sid]["words"]), None)
            out[group][query] = dict(expected=answer, ranks=ranks, top=index.rank(query)[:5])
    return out
