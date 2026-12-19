"""Compile public research into bounded Dreamscape questions, never into commands."""
import ast
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re

PATH = "argiope/dream-genome.json"
ROOT = Path(__file__).resolve().parents[1]
# This vocabulary only asks what to try. Negative evidence is also a reason to probe.
CUES = {
    "relief": r"slopes?|terrain|uneven|hills?|relief|ridges?",
    "grip": r"grip|traction|slip\w*|sand",
    "light": r"dusk|lights?|lamps?|illumination",
    "corner": r"corners?|walls?|stall\w*|block\w*|escape\w*",
    "forecast": r"predict\w*|forecast\w*|rehears\w*",
}
CHALLENGES = {
    "crosswind": r"crosswinds?|wind|drift\w*",
    "gusts": r"gusts?|buffeting|wind bursts?",
    "drag": r"drag|resistance|thick sand",
    "patches": r"patches|checkerboard|mixed surfaces?",
    "blackout": r"blackouts?|darkness|lights? (?:vanish\w*|disappear\w*|goes out)",
    "reversal": r"revers\w*|turns? back",
    "pressure": r"wall pressure|blocked roll|pinned|pushed against",
}
CUES.update(CHALLENGES)
NAMES = {"yang", "yin", "lumen", "aurora", "aster"}
NAMES_TITLE = {name.title() for name in NAMES}
BITS = {"relief": 1, "grip": 2, "light": 4, "corner": 1, "forecast": 3}


def stamp(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class Journal(HTMLParser):
    def __init__(self):
        super().__init__()
        self.entries = {}
        self.anchor = self.words = None

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.anchor = dict(attrs).get("id")
        if tag == "p" and self.anchor:
            self.words = []

    def handle_data(self, data):
        if self.words is not None:
            self.words.append(data)

    def handle_endtag(self, tag):
        if tag == "p" and self.words is not None:
            self.entries.setdefault(self.anchor, []).append(" ".join("".join(self.words).split()))
            self.words = None
        if tag == "article":
            self.anchor = self.words = None


def compile_genome(journal, cave, studies, previous=None):
    tree = Journal()
    tree.feed(journal)
    tree.close()
    entries = {"journal/#"+k: v for k, v in tree.entries.items()}
    revisions = {"journal": stamp(journal)}
    if cave:
        # The public December timeline uses an array of literal five-field stops.
        found = re.search(r"(?ms)^const\s+stops\s*=\s*(\[.*?^\])", cave)
        if not found:
            raise ValueError("Missing timeline stops")
        stops = ast.literal_eval(found[1])
        revisions["stops"] = stamp(stops)
        for day, title, story, url, label in stops:
            key = "timeline/#"+str(day)
            if key in entries:
                raise ValueError("Duplicate painted day")
            entries[key] = [title+" "+story]
    for g in studies:
        # Restrict studies to public rolling work. No procedure, local log or private memory.
        if set(g.get("parts", [])) & (NAMES_TITLE | {"Dreamscape", "Frankenbolt"}):
            revisions["study/"+g["id"]] = stamp(g)
            text = " ".join(str(g.get(k, "")) for k in ("title", "question", "mechanism", "observe", "limits"))
            entries["study/"+g["id"]] = [" ".join(g["parts"])+" "+text]

    genes = {}
    for source, paragraphs in sorted(entries.items()):
        for paragraph in paragraphs:
            words = paragraph.casefold()
            targets = sorted(NAMES.intersection(re.findall(r"\b[a-z]+\b", words)))
            if not targets and re.search(r"\b(?:dreamscape|frankenbolts?)\b", words):
                targets = ["all"]
            if not targets:
                continue
            for cue, pattern in CUES.items():
                if re.search(r"\b(?:"+pattern+r")\b", words):
                    for target in targets:
                        key = (source, target, cue)
                        genes.setdefault(key, set()).add(stamp(paragraph))
    loci = [dict(source=s, target=t, cue=c, revision=stamp(sorted(ids)))
            for (s,t,c), ids in sorted(genes.items())]
    current = dict(version=1, timeline=stamp(revisions), records=len(entries), genes=loci)
    history = []
    if previous:
        history = list(previous["history"])
        if previous["version"] != 1 or previous["head"] != stamp(
                {k:v for k,v in previous.items() if k != "head"}):
            raise ValueError("Invalid Dream genome history")
        if any(previous[k] != v for k,v in current.items()):
            # Archive only superseded loci. Retired ideas remain inspectable
            # but cannot enter the pool read by a new lesson.
            history.append(dict(head=previous["head"], timeline=previous["timeline"],
                                retired=[g for g in previous["genes"] if g not in loci]))
    current["history"] = history
    return dict(current, head=stamp(current))


def proposal(brain, index, path=None):
    """Rotate relevant loci deterministically. Keep the chosen locus for replay."""
    genome = json.loads((path or ROOT/"docs"/PATH).read_bytes())
    head = genome.pop("head")
    if genome["version"] != 1 or stamp(genome) != head:
        raise ValueError("Unknown research genome")
    target = brain.split("_")[0]
    if target in ("soft", "firm"):
        target = "aster"
    pool = [g for g in genome["genes"] if g["target"] in (target, "all")]
    # Try specific evidence first, then broader questions. Iterate both.
    pool.sort(key=lambda g:(g["target"] == target, g["source"]), reverse=True)
    if not pool:
        return None
    gene = pool[index % len(pool)]
    if gene["cue"] not in CUES:
        raise ValueError("Unsupported dream cue")
    return dict(head=head, timeline=genome["timeline"], gene=gene)


def express(proposal, variation):
    from .dream_dna import recipe
    cue = proposal["gene"]["cue"]
    position = [.036, .036] if cue == "corner" else [.15, .115]
    # Keep one challenge in isolation, using the individual's measured phase.
    x, y = variation["offset"]
    if cue in CHALLENGES:
        if cue == "pressure":
            position = [.04, .115]
        mask = 4 if cue in ("blackout", "reversal") else 0
        return dict(recipe(mask, [y, -x], position), challenge=cue)
    return recipe(BITS[cue], [y, -x], position,
                  variation["gripOffset"] if BITS[cue] & 2 else None)
