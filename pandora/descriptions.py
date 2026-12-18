"""Read the text of WordNet noun senses. The drawing catalog stays downstream."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import zipfile

from .animal_hive import NAMES

HOME = Path(__file__).resolve().parents[1]/"escher"/"descriptions"
# Genesis 5f4d5663, chomsky/genesis.py
SHA = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
STOP = set("draw paint sketch picture show of me the a an and is that it with or in on from to by has its having usually any several very for as at".split())


def digest(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected WordNet archive")
    with zipfile.ZipFile(path) as archive:
        data = archive.read("wordnet/data.noun").decode("ascii")
        license_text = archive.read("wordnet/LICENSE")
    senses = []
    for line in data.splitlines():
        if line.startswith(" "):
            continue
        spec, gloss = line.split("|", 1)
        fields = spec.split()
        if fields[1] != "05":  # noun.animal, no parent or child pointers
            continue
        names = [s.lower().replace("_", " ") for s in fields[4:4+2*int(fields[3], 16):2]]
        senses.append([fields[0], names, gloss.strip()])
    return senses, license_text


def stems(text):
    return {word.removesuffix("s") if len(word)>3 else word
            for word in re.findall("[a-z]+", text.lower()) if word not in STOP}


def young(gloss):
    # A deliberately narrow English pattern. Keep alternatives unresolved.
    match = re.fullmatch(r"(?:a |an )?young (?:domestic )?([a-z]+)", gloss.lower())
    return match[1] if match else None


class Reader:
    def __init__(self, rows):
        self.by_word = defaultdict(list)
        self.rows = {}
        self.index = defaultdict(set)
        for sid, names, gloss in rows:
            self.rows[sid] = dict(sense=sid, words=names, description=gloss)
            for word in names:
                self.by_word[word].append(sid)
            for term in stems(gloss):
                self.index[term].add(sid)

    def read(self, request):
        if not request.strip() or len(request) > 160:
            raise ValueError("Expected a short description")
        noun = re.sub(r"^(?:(?:draw|paint|sketch|show) )?(?:(?:a|an|the) )?", "",
                      request.strip().lower().rstrip(".!?"))
        if noun in self.by_word:
            hits = self.by_word[noun]
            # Read definitions before mapping species to available references.
            relations = [young(self.rows[i]["description"]) for i in hits]
            species = relations[0] if len(set(relations)) == 1 else None
            if species and species in self.by_word:
                return self.result(request, hits, species, "young", True)
            if noun.upper() in NAMES:
                return self.result(request, hits, noun, "literal", True)
            return self.result(request, hits, None, "unknown", False)
        terms = stems(noun)
        # Exact intersections expose both absent words and ambiguous matches.
        hits = sorted(set.intersection(*(self.index.get(t,set()) for t in terms))) if terms else []
        species = self.rows[hits[0]]["words"][0] if len(hits) == 1 and len(terms) >= 2 else None
        return self.result(request, hits, species, "description", False)

    def result(self, request, hits, species, relation, allow):
        proxy = species.upper() if species and species.upper() in NAMES else "NONE"
        return dict(request=request, relation=relation, species=species,
                    reference=proxy, choice=proxy if allow else "NONE",
                    matches=len(hits), evidence=[self.rows[i] for i in hits[:4]])


def load():
    return Reader(json.loads((HOME/"animals.json").read_bytes()))


def main(opts):
    if opts.search:
        from .description_search import Search
        print(json.dumps(Search(load()).explain(opts.search), indent=2))
    elif opts.archive:
        rows, notice = digest(opts.archive)
        expected = [line.rstrip() for line in notice.rstrip().splitlines()]
        if rows != json.loads((HOME/"animals.json").read_bytes()) or expected != (HOME/"LICENSE").read_bytes().splitlines():
            raise ValueError("Dictionary or license diverged")
        print(f"Matched {len(rows)} animal senses and the license.")
    elif opts.study:
        from .description_study import study
        data = study()
        if data != json.loads((HOME/"study.json").read_bytes()):
            raise ValueError("Study diverged")
        print(data["scores"])
    else:
        print(json.dumps(load().read(opts.read), indent=2))
