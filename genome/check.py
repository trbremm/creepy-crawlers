"""The judge of the genome language: one registry of words (genome/words.json), checked against what programs do.

    python genome/check.py              every check; exit 1 on any failure (runs in repo-checks, about 2 s)
    python genome/check.py --bless      rewrite genome/golden.json and genome/margin.json (the diff is the review)
    python genome/check.py --admit WORD the growth rule's scorecard for one word (path or last part of it)
    python genome/check.py --census     which card keys a program reads, per card

Nothing is trained and nothing is random. The spec is genome/SPEC.md; read it before adding a word.

What is checked (ids as in SPEC.md):
  C1 closed world   every key of every body card is a registered word, or was margin already (genome/margin.json);
                    a new unregistered key fails. Margin can only shrink.
  C2 types          each registered word's value has its type, and the cross-field invariants I1.. hold on every
                    card that claims the core (the 13 known broken cards are refused, without cue).
  C3 readers        the designer is run on every card with its reads recorded: a read of an unregistered key fails
                    (no program may read the margin), and a core or trial word nothing reads fails (a dead word).
  C4 one meaning    every word is flipped alone on every card that has it. The grown sheet must change (the word
                    makes a distinction), and where the word can be said back from the sheet, what is said back must
                    be the flipped value (designer and reader-back agree on what the word means).
  C5 golden         old cards grow the same sheet, line for line, and no more lines that their hand brain lacks.
  C6 genes          pulse and vernier genes: types, and the beat said back by arithmetic equals the beat asked.
  C7 front door     a request and the genome written for it must name the same numbers (held-out requests).
  C8 registry       rows complete; trial words have an owner and a review date; a retired name is never reused.
"""
import argparse
import copy
import datetime
import glob
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"autobrain"))

if __name__ == "__main__" and sys.argv[1:] == ["--frankenbolt"]:
    from mendel import frankenbolt
    print(frankenbolt.check())
    sys.exit(0)

if __name__ == "__main__" and sys.argv[1:2] == ["--legacy-root"]:
    # Read a complete older tree without writing it or changing its baseline.
    from mendel import frankenbolt
    print(frankenbolt.check())
    ROOT = Path(sys.argv[2]).resolve()
    sys.argv[1:3] = []
    if "--bless" in sys.argv:
        sys.exit("Cannot bless an external baseline")
    sys.path.insert(0, str(ROOT/"autobrain"))
    sys.path.insert(0, str(ROOT))
elif not (ROOT/"autobrain/design.py").exists():
    sys.exit("Full check needs --legacy-root PATH with autobrain and vernier. For the rolling body use --frankenbolt.")

import design                                    # noqa: E402  (autobrain/design.py)
import gaits                                     # noqa: E402  (autobrain/gaits.py)
from volumes import genome as pulse, ladder as L  # noqa: E402
from vernier import grow as vernier              # noqa: E402

design.EXTRA_FUNCTIONS.update(gaits.FUNCTIONS)
L.FUNCTIONS.update(design.EXTRA_FUNCTIONS)

REG = json.loads((HERE/"words.json").read_text(encoding="utf-8"))
if ROOT != HERE.parent:
    REG["words"] = [w for w in REG["words"] if w["dialect"] != "frankenbolt"]
    del REG["dialects"]["frankenbolt"]
    if REG != json.loads((ROOT/"genome/words.json").read_bytes()):
        sys.exit("Legacy registry differs")
def dialect_words(d):
    return {w["path"]: w for w in REG["words"] if w["dialect"] == d}


CARD_WORDS = dialect_words("body-card")
PORT_GROUPS = ("senses", "actions")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cards():
    return {Path(f).name.replace(".body.json", ""): load(f) for f in sorted(glob.glob(str(ROOT/"autobrain/bodies/*.body.json")))}


# ------------------------------------------------------------------ paths

def join(p, k):
    if p in PORT_GROUPS:
        return p + ".*"                          # a port's name is the card's own; the language sees "a port"
    return f"{p}.{k}" if p else k


def paths(x, p=""):
    """Every key path of a card, port names and list positions folded away."""
    if isinstance(x, dict):
        for k, v in x.items():
            q = join(p, k)
            if p not in PORT_GROUPS:
                yield q
            yield from paths(v, q)
    elif isinstance(x, list):
        for v in x:
            if isinstance(v, (dict, list)):
                yield from paths(v, p + "[]")


def word_for(path, table=None):
    """The registered word a path belongs to: itself, or the nearest registered ancestor that swallows its
    children (type map, prose block or margin)."""
    table = CARD_WORDS if table is None else table
    if path in table:
        return table[path]
    parts = path.split(".")
    for i in range(len(parts) - 1, 0, -1):
        w = table.get(".".join(parts[:i]))
        if w:
            return w if w["type"] in ("map", "margin") else None
    return None


# ------------------------------------------------------------------ C3: record what the designer reads

READS = set()


class Rec(dict):
    """A dict that notes which of its keys a program asked for."""
    _p = ""

    def _note(self, k):
        if isinstance(k, str) and self._p not in PORT_GROUPS:
            READS.add(join(self._p, k))

    def __getitem__(self, k):
        self._note(k)
        return dict.__getitem__(self, k)

    def get(self, k, d=None):
        self._note(k)
        return dict.get(self, k, d)

    def __contains__(self, k):
        self._note(k)
        return dict.__contains__(self, k)


class RecList(list):
    pass


def rec(x, p=""):
    if isinstance(x, dict):
        r = Rec()
        r._p = p
        for k, v in x.items():
            dict.__setitem__(r, k, rec(v, join(p, k)))
        return r
    if isinstance(x, list):
        return RecList(rec(v, p + "[]") if isinstance(v, (dict, list)) else v for v in x)
    return x


def grow(card, record=False):
    """The designer as merged (design.py + gaits.py) on one card: the sheet, its want lines, or why it stopped."""
    c = rec(card) if record else copy.deepcopy(card)
    T = design.Trace()
    try:
        sheet = design.derive_sheet(c, T, "general")
        numbers = gaits.extend(c, sheet, T) if len(c["body"].get("gaits", [])) > 1 else None
        _, lines = L.check_sheet(sheet)
    except Exception as err:                      # noqa: BLE001 - the designer was written on three bodies
        return dict(stopped=f"{type(err).__name__}: {err}")
    return dict(sheet=json.loads(json.dumps(sheet)), numbers=numbers,
                lines={w: (ln["does"], tuple(ln.get("senses", [])), tuple(ln["acts"])) for w, ln in lines.items()})


def canon(out):
    return json.dumps(out if "stopped" in out else [out["sheet"], out["numbers"]], sort_keys=True)


def digest(out):
    return hashlib.sha256(canon(out).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ C2: types and invariants

def type_ok(t, v, card=None):
    if t in ("map", "margin", "block"):
        return True
    if t == "prose":
        return isinstance(v, str) and v != ""
    if t == "bool":
        return isinstance(v, bool)
    if t == "int":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "range":
        return isinstance(v, list) and len(v) == 2 and all(type_ok("number", x) for x in v) and v[1] > v[0]
    if t == "name":
        return isinstance(v, str) and re.fullmatch(r"[a-z][a-z0-9_]*", v) is not None
    if t == "sense":
        return isinstance(v, str) and v in card["senses"]
    if t == "list of names":
        return isinstance(v, list) and all(isinstance(x, str) and x for x in v)
    if t.startswith("one of "):
        return v in [x.strip() for x in t[7:].split("|")]
    if t.startswith("int >= "):
        return type_ok("int", v) and v >= int(t[7:])
    if t.startswith("number > "):
        return type_ok("number", v) and v > float(t[9:])
    raise ValueError(f"words.json uses a type check.py does not know: {t}")


def values(card, path):
    """Every (holder, key, value) on a card for a word path."""
    def walk(x, parts):
        if not parts:
            return
        k, rest = parts[0], parts[1:]
        if k == "*":
            for v in x.values():
                yield from walk(v, rest)
        elif k.endswith("[]"):
            for v in x.get(k[:-2], []) if isinstance(x, dict) else []:
                if not rest:
                    continue
                if isinstance(v, dict):
                    yield from walk(v, rest)
        elif isinstance(x, dict) and k in x:
            if rest:
                yield from walk(x[k], rest)
            else:
                yield x, k, x[k]
    return list(walk(card, path.split(".")))


def _ports(c):
    return [(g, n, p) for g in PORT_GROUPS for n, p in c.get(g, {}).items() if isinstance(p, dict)]


INVARIANTS = {
    "I1": lambda c: all(p.get("size") == {"pair": 2, "dip": 1, "arrow": 2}.get(p.get("code"), p.get("size"))
                        and (p.get("code") != "ring" or (isinstance(p.get("size"), int) and p["size"] >= 3))
                        for _, _, p in _ports(c)),
    "I2": lambda c: c["body"].get("locomotion") != "walk" or (
        type_ok("int >= 1", c["body"].get("legs_per_segment"))
        and any(a.get("size") == c["body"]["segments"]*c["body"]["legs_per_segment"] for a in c["actions"].values())
        and all(a.get("size") == c["body"]["segments"]*c["body"]["legs_per_segment"]
                for a in c["actions"].values() if a.get("at") == "legs")),
    "I3": lambda c: c["body"].get("locomotion") != "undulate" or all(
        type_ok("number > 0", c["numbers"].get(k)) for k in ("wave_amp", "steer_gain")),
    "I4": lambda c: not any(n.get("arousal") for n in c["needs"]) or (
        isinstance(c["numbers"].get("vigour"), dict)
        and all(type_ok("number", c["numbers"]["vigour"].get(k)) for k in ("full", "cruise", "max"))
        and c["numbers"]["vigour"]["cruise"] < c["numbers"]["vigour"]["full"] <= c["numbers"]["vigour"]["max"]
        and type_ok("number > 0", c["numbers"].get("food_seen_level")) and c["numbers"]["food_seen_level"] < 1),
    "I5": lambda c: isinstance(c["numbers"].get("beat_ticks"), int) and c["numbers"]["beat_ticks"] >= 4
    and c["numbers"]["beat_ticks"] % 2 == 0,
    "I6": lambda c: len(c["needs"]) >= 1,
}


def form(card, strict=True):
    """Why a card is not well formed in the core: a list of reasons, empty when it is."""
    bad = []
    for path, w in CARD_WORDS.items():
        if w["status"] in ("margin", "retired"):
            continue
        found = values(card, path)
        if w.get("required") and strict and not found and path.count("[]") == 0 and "*" not in path:
            bad.append(f"{path}: missing")
        for holder, k, v in found:
            try:
                ok = type_ok(w["type"], v, card)
            except Exception:                     # noqa: BLE001
                ok = False
            if not ok:
                bad.append(f"{path}: {json.dumps(v)[:50]} is not {w['type']}")
    for g, n, p in _ports(card):
        for k in ("code", "size", "range", "sign"):
            if k not in p:
                bad.append(f"{g}.{n}.{k}: missing")
    for n in card.get("needs", []):
        for k in ("what", "sensed_by", "approach"):
            if k not in n:
                bad.append(f"needs[].{k}: missing")
    if not bad and strict:
        for i, f in INVARIANTS.items():
            try:
                ok = f(card)
            except Exception:                     # noqa: BLE001
                ok = False
            if not ok:
                bad.append(f"{i}: {REG['invariants'][i]}")
    return bad


# ------------------------------------------------------------------ C4: flip a word, say the genome back

DELETE = object()                                # an optional word with one legal value flips to "absent"


def animal(card_name):
    return card_name.replace("_motor", "")       # two cards of one animal are one witness


def flip(w, v, card):
    """A different, still well-typed value for a word; None when the type has no second value here."""
    t = w["type"]
    if "flip" in w:
        return w["flip"] if v != w["flip"] else w.get("flip2")
    if t == "bool":
        return not v
    if t.startswith("int"):
        return v + 2                             # keeps an even beat even
    if t.startswith("number"):
        return round(v*1.25, 6) if v else 0.5
    if t == "range":
        return [v[0], round(v[0] + (v[1] - v[0])*1.25, 6)]
    if t.startswith("one of "):
        other = next((x.strip() for x in t[7:].split("|") if x.strip() != v), None)
        return other if other is not None or w.get("required") else DELETE
    if t in ("prose", "name"):
        return v + ("_x" if t == "name" else " (changed)")
    if t == "sense":
        return next((s for s in card["senses"] if s != v), None)
    if t == "list of names":
        return v + ["extra"]
    return None


def ports_in(scope):
    yield from scope.get("ports", {}).items()
    for s in scope.get("scopes", []):
        yield from ports_in(s)


def wants_in(scope):
    yield from scope.get("wants", [])
    for s in scope.get("scopes", []):
        yield from wants_in(s)


def say_back(out):
    """Read a card back from the sheet it grew: only what the sheet's own numbers and lines state. Arithmetic,
    no rule of the designer is called. Keys are word paths with the port or need named."""
    sheet, said = out["sheet"], {}
    root = sheet["scope"]
    said["sentence"] = sheet.get("sentence")
    said["name"] = root["id"]
    wants = list(wants_in(root))
    for name, p in ports_in(root):
        group = {"sense": "senses", "act": "actions"}.get(p.get("role"))
        if group:
            for k in ("code", "size", "range", "sign"):
                if p.get(k) is not None:
                    said[f"{group}.{name}.{k}"] = p[k]
            if p.get("tick_ms") is not None:
                said["tick_ms"] = p["tick_ms"]
    for w in wants:
        par = w.get("params", {})
        if w["does"] == "oscillate" and "period_ticks" in par:
            said["numbers.beat_ticks"] = par["period_ticks"]
        if w["does"] == "relay" and "joints" in par:
            said["body.segments"] = par["joints"]
        if w["does"] == "mix":
            if "AMP" in par:
                said["numbers.wave_amp"] = par["AMP"]
            if "GS" in par:
                said["numbers.steer_gain"] = par["GS"]
        if w["does"] == "travel_wave":
            said["body.locomotion"] = "undulate"
        if w["does"] == "step":
            said["body.locomotion"] = "walk"
        if w["does"] == "arrive":
            said["needs.arrive"] = w["senses"][0]
    does = Counter(w["does"] for w in wants)
    allp = dict(ports_in(root))
    for w in wants:
        if w["does"] == "step":
            said["legs"] = allp.get(w["acts"][0], {}).get("size")
    toward = [w for w in wants if w["does"] == "turn_toward"]
    said["approach"] = bool(toward)
    said["keep_off"] = bool(does["turn_away"])
    said["arousal"] = bool(does["want_level"])
    said["choose"] = bool(does["choose"])
    s = dict(ports_in(root)).get("s")
    if s:
        said["numbers.steer_max"] = s["range"][1]
    return said


def sentence(said):
    """What was said back, as one plain line a person can hold against the card's own sentence."""
    bits = [f"A body that {'undulates' if said.get('body.locomotion') == 'undulate' else 'walks' if said.get('body.locomotion') == 'walk' else 'has no gait the sheet states'}"]
    if "body.segments" in said:
        bits.append(f"over {said['body.segments']} joints")
    if said.get("legs"):
        bits.append(f"on {said['legs']} legs")
    if "numbers.beat_ticks" in said:
        bits.append(f"on a beat of {said['numbers.beat_ticks']} ticks")
    bits.append("turns toward what it senses" if said.get("approach") else "turns toward nothing")
    if said.get("keep_off"):
        bits.append("turns away from what presses on it")
    if said.get("arousal"):
        bits.append("hurries while it senses it")
    if said.get("choose"):
        bits.append("chooses a gait by cost")
    if "needs.arrive" in said:
        bits.append(f"stops when its sense '{said['needs.arrive']}' fires")
    return ", ".join(bits) + "."


def card_value(card, key):
    """The card's own value for a say-back key, or a marker when the key is a summary the card has no single word for."""
    parts = key.split(".")
    if key == "approach":
        return None
    x = card
    for p in parts:
        if not isinstance(x, dict) or p not in x:
            return None
        x = x[p]
    return x


def said_for(path, holder_name, said):
    """What say_back states about a word on one holder (port name), or None when the sheet does not state it."""
    if path.startswith(PORT_GROUPS) and ".*." in path:
        return said.get(path.replace("*", holder_name))
    return said.get(path)


def flips(all_cards, only=None):
    """C4. Flip every word alone on every card that has it."""
    rows = {}
    conform = REG["dialects"]["body-card"]["conform"]
    base = {n: grow(c) for n, c in all_cards.items()}
    for path, w in CARD_WORDS.items():
        if w["status"] in ("margin", "retired") or w["type"] in ("map", "block", "margin"):
            continue
        if only and path != only:
            continue
        row = rows.setdefault(path, dict(tried=0, changed=0, refused=0, said=0, said_wrong=[], on=[], misused=[], stops=0, examples=[]))
        for name, card in all_cards.items():
            if "stopped" in base[name]:
                continue                          # a body the designer stops on tells nothing about one word
            for i, (holder, k, v) in enumerate(values(card, path)):
                mutant = copy.deepcopy(card)
                h2, _, _ = values(mutant, path)[i]
                if not type_ok(w["type"], v, card):
                    if name not in row["misused"]:
                        row["misused"].append(name)   # the card writes the word with another meaning
                    continue
                new = flip(w, v, card)
                if new is None:
                    continue
                if new is DELETE:
                    del h2[k]
                else:
                    h2[k] = new
                row["tried"] += 1
                ex = dict(card=name, was=v, now="(absent)" if new is DELETE else new,
                          port=next((n for g in PORT_GROUPS for n, p in mutant.get(g, {}).items() if p is h2), None))
                row["examples"].append(ex)
                why = form(mutant) if conform and name in conform else []
                if why:
                    ex["result"] = "refused by the judge: " + why[0]
                    row["refused"] += 1           # the judge of form already tells this flip apart
                    if animal(name) not in row["on"]:
                        row["on"].append(animal(name))
                    continue
                out = grow(mutant)
                if canon(out) != canon(base[name]):
                    row["changed"] += 1
                    if animal(name) not in row["on"]:
                        row["on"].append(animal(name))
                if "stopped" in out:
                    row["stops"] += 1
                    ex["result"] = "the designer stops: " + out["stopped"][:80]
                    continue
                ex["result"] = ("same sheet. " if canon(out) == canon(base[name]) else "") + sentence(say_back(out))
                ex["lines"] = len(out["lines"])
                holder_name = ex["port"]
                back = said_for(path, holder_name, say_back(out))
                if back is not None and new is not DELETE:
                    if back == new:
                        row["said"] += 1
                    else:
                        row["said_wrong"].append(f"{name}: wrote {json.dumps(new)[:40]}, sheet says {json.dumps(back)[:40]}")
    return rows, base


# ------------------------------------------------------------------ C5: golden outputs and phantom lines

def hand_lines(name):
    if name == "fish":
        _, lines = L.check_sheet(load(ROOT/"volumes/ladder/twowant2.sheet.json"))
        return [dict(want=w, does=ln["does"], senses=list(ln.get("senses", [])), acts=list(ln["acts"])) for w, ln in lines.items()]
    f = ROOT/f"autobrain/bodies/{name}.hand.json"
    return load(f)["lines"] if f.exists() else None


def score(out, hand):
    """Hand lines grown back exactly, and lines grown whose verb the hand brain does not have left (phantoms)."""
    if "stopped" in out or hand is None:
        return dict(lines=None, exact=None, phantoms=None)
    g = out["lines"]
    exact = sum(g.get(h["want"]) == (h["does"], tuple(h["senses"]), tuple(h["acts"])) for h in hand)
    extra = Counter(v for v, _, _ in g.values()) - Counter(h["does"] for h in hand)
    return dict(lines=len(g), exact=exact, phantoms=sum(extra.values()))


def golden(all_cards, base):
    return {n: dict(sheet=digest(base[n]), stopped=base[n].get("stopped"), **score(base[n], hand_lines(n))) for n in all_cards}


# ------------------------------------------------------------------ C6, C7: genes and the front door

NUMBER_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split())}
NUMBER_WORDS.update(dict(second=2, third=3, fourth=4, fifth=5, sixth=6, seventh=7, eighth=8, ninth=9, tenth=10,
                         twelfth=12, sixteenth=16, other=2, dozen=12))


ARITHMETIC = set("twice half double triple thrice times time per fast faster often slow slower".split())


def numbers_in(text):
    t = text.lower()
    found = {int(x) for x in re.findall(r"\d+", t)}
    found |= {NUMBER_WORDS[w] for w in re.findall(r"[a-z]+", t) if w in NUMBER_WORDS}
    return found


def say_gene(g):
    return f"Flash every {g['target']} ticks"


def door_guard(request, g):
    """A front door's genome is kept only if the request names the beat the genome says back, and no other number."""
    asked = numbers_in(request)
    if set(re.findall(r"[a-z]+", request.lower())) & ARITHMETIC:
        return False                             # the beat is computed, not named: only a reader can confirm it
    return asked == {g["target"]}


def crt(pitches, entries):
    p, q = pitches
    hits = [b for b in range(1, p*q + 1) if b % p == entries[0] and b % q == entries[1]]
    return hits[0] if len(hits) == 1 else None


def genes():
    bad, n = [], 0
    for t in range(4, 17, 2):
        g = pulse.gene(f"Flash every {t} ticks")
        n += 1
        for path, w in dialect_words("pulse-gene").items():
            if not gene_type_ok(w, g.get(path)):
                bad.append(f"pulse gene {t}: {path} = {g.get(path)} is not {w['type']}")
        if pulse.gene(say_gene(g)) != g:
            bad.append(f"pulse gene {t}: said back as '{say_gene(g)}', which reads as another genome")
        if set(g) != set(dialect_words("pulse-gene")):
            bad.append(f"pulse gene {t}: fields {sorted(g)} are not the registered ones")
    for d in range(1, 201):
        if vernier.pitches(d) is None:            # beats the two-ring gene has no pitches for
            continue
        g = vernier.gene(d)
        n += 1
        if crt(g["pitches"], g["entries"]) != d or g["beat"] != d:
            bad.append(f"vernier gene {d}: pitches {g['pitches']} entries {g['entries']} say back {crt(g['pitches'], g['entries'])}")
        if set(g) != set(dialect_words("vernier-gene")):
            bad.append(f"vernier gene {d}: fields {sorted(g)} are not the registered ones")
    return bad, n


def gene_type_ok(w, v):
    t = w["type"]
    if t.startswith("int in "):
        lo, hi = map(int, t[7:].split(".."))
        return isinstance(v, int) and lo <= v <= hi
    if t == "list of +1|-1":
        return isinstance(v, list) and v and all(x in (1, -1) for x in v)
    if t == "lattice step":
        return v in ([1, 0], [0, 1], [-1, 0], [0, -1])
    return type_ok(t, v)


def front_door():
    """Held-out requests (written before any door existed). For each with a beat: the right genome must be kept,
    and every wrong beat 4..16 must be refused."""
    items = load(ROOT/"autobrain/frontdoor/heldout.json")["items"]
    kept = wrong_kept = wrong = right = 0
    for request, target in items:
        if target is None:
            continue
        right += 1
        kept += door_guard(request, dict(target=target))
        for t in range(4, 17, 2):
            if t != target:
                wrong += 1
                wrong_kept += door_guard(request, dict(target=t))
    l140 = door_guard("Flash every 100 ticks", dict(target=10))   # the trained door's own mistake (L140)
    return dict(requests=right, right_kept=kept, wrong=wrong, wrong_kept=wrong_kept + l140, l140_kept=l140)


# ------------------------------------------------------------------ C8: the registry itself

STATUS = ("core", "trial", "margin", "retired")
NEEDED = ("path", "dialect", "kind", "type", "status", "since", "means")


def registry():
    bad, seen = [], set()
    for w in REG["words"]:
        for k in NEEDED:
            if k not in w:
                bad.append(f"{w.get('path', '?')}: row lacks '{k}'")
        key = (w.get("dialect"), w.get("path"))
        if key in seen:
            bad.append(f"{w['path']}: registered twice in {w['dialect']} (a name has one meaning, for ever)")
        seen.add(key)
        if w.get("status") not in STATUS:
            bad.append(f"{w['path']}: status {w.get('status')} is not one of {STATUS}")
        if w.get("dialect") not in REG["dialects"]:
            bad.append(f"{w['path']}: dialect {w.get('dialect')} is not declared")
        if w.get("status") == "trial":
            for k in ("owner", "review_by", "lacks"):
                if not w.get(k):
                    bad.append(f"{w['path']}: a trial word names its '{k}'")
        if w.get("status") == "core" and w.get("dialect") == "body-card" and w["type"] not in ("block", "map") \
                and not w.get("silent") and not w.get("blind"):
            bad.append(f"{w['path']}: a core word names its blind witness")
        if w.get("status") in ("core", "trial") and w.get("since", 1) > 1 and w["type"].startswith(("number", "int")) \
                and not w.get("unit"):
            bad.append(f"{w['path']}: a number admitted after version 1 states its unit")
    names = {}
    for w in REG["words"]:
        if w.get("status") in ("core", "trial"):
            last = w["path"].split(".")[-1].replace("[]", "")
            other = names.setdefault((w["dialect"], last), w)
            if (other["kind"], other["type"]) != (w["kind"], w["type"]):
                bad.append(f"{w['path']} and {other['path']}: one name, two meanings ({w['type']} and {other['type']}). "
                           f"A name means one thing wherever it stands")
    for i in INVARIANTS:
        if i not in REG["invariants"]:
            bad.append(f"invariant {i} is checked but not written in words.json")
    for i in REG["invariants"]:
        if i not in INVARIANTS:
            bad.append(f"invariant {i} is written in words.json but check.py has no test for it")
    return bad


def overdue():
    today = datetime.date.today().isoformat()
    return [f"{w['path']} (owner {w['owner']}, review by {w['review_by']})" for w in REG["words"]
            if w.get("status") == "trial" and w.get("review_by", "9") < today]


# ------------------------------------------------------------------ the mutants of autobrain/dna/mutants.py, without cue

def known_mistakes():
    sys.path.insert(0, str(ROOT/"autobrain"/"dna"))
    import mutants as M                           # noqa: E402
    refused, passed, said_differs = 0, 0, 0
    rows = []
    for mu in M.MUTANTS:
        c = copy.deepcopy(M.CARDS[mu["card"]])
        mu["f"](c)
        bad = form(c)
        if mu["wellformed"]:
            a, b = grow(M.CARDS[mu["card"]]), grow(c)
            differs = "stopped" in b or sentence(say_back(a)) != sentence(say_back(b)) or say_back(a) != say_back(b)
            passed += not bad
            said_differs += differs
            rows.append(dict(why=mu["why"], wellformed=True, form="passes" if not bad else bad[0],
                             said_back=None if "stopped" in b else sentence(say_back(b)), differs=differs))
        else:
            refused += bool(bad)
            rows.append(dict(why=mu["why"], wellformed=False, form=bad[0] if bad else "PASSES"))
    n_bad = sum(not m["wellformed"] for m in M.MUTANTS)
    return dict(malformed=n_bad, refused=refused, wrong_meaning=len(M.MUTANTS) - n_bad, wrong_meaning_pass_form=passed,
                wrong_meaning_said_back_differs=said_differs, rows=rows)


# ------------------------------------------------------------------ run

def census(all_cards):
    per, read_all = {}, set()
    for name, card in all_cards.items():
        READS.clear()
        out = grow(card, record=True)
        have = set(paths({k: v for k, v in card.items()}))
        read = {p for p in READS if p in have or word_for(p)}
        per[name] = dict(keys=len(have), read=sorted(read & have), asked=sorted(READS), stopped=out.get("stopped"))
        read_all |= set(READS)
    return per, read_all


def run(bless=False, report_path=None):
    fails, notes = [], []
    all_cards = cards()
    fails += [f"C8 {x}" for x in registry()]

    # C1 closed world, with the margin as a ratchet
    margin_file = HERE/"margin.json"
    margin = load(margin_file)["cards"] if margin_file.exists() else {}
    now_margin = {}
    for name, card in all_cards.items():
        unreg = sorted({p for p in paths(card) if word_for(p) is None})
        now_margin[name] = unreg
        for p in unreg:
            if not bless and p not in margin.get(name, []):
                fails.append(f"C1 {name}: '{p}' is not a word of the language. Register it in genome/words.json "
                             f"(SPEC.md, growth rule) or put it under cannot_say")
    n_margin = len({p for v in now_margin.values() for p in v})
    for d, spec in REG["dialects"].items():      # the small dialects are closed at their top level
        if not spec.get("closed"):
            continue
        table = dialect_words(d)
        for f in sorted(glob.glob(str(ROOT/spec["files"]))):
            doc = load(f)
            for k, v in doc.items():
                w = table.get(k)
                if w is None:
                    fails.append(f"C1 {Path(f).name}: '{k}' is not a word of the {d} dialect (genome/words.json)")
                elif w["type"].startswith(("one of", "int", "number", "name")) and not type_ok(w["type"], v):
                    fails.append(f"C2 {Path(f).name}: {k} = {json.dumps(v)[:40]} is not {w['type']}")

    # C2 types on every card: full form where the card claims the core, word types everywhere
    core_cards = REG["dialects"]["body-card"]["conform"]
    for name, card in all_cards.items():
        bad = form(card, strict=name in core_cards)
        if name in core_cards:
            fails += [f"C2 {name}: {b}" for b in bad]
        elif bad:
            notes.append(f"{name}: outside the core in {len(bad)} place(s), e.g. {bad[0]}")
    mistakes = known_mistakes()
    if mistakes["refused"] != mistakes["malformed"]:
        fails.append(f"C2 known broken cards refused: {mistakes['refused']} of {mistakes['malformed']}")

    # C3 readers
    per, read_all = census(all_cards)
    for p in sorted(read_all):
        w = word_for(p)
        if w is None or (w["status"] == "margin" and w["type"] != "map"):
            fails.append(f"C3 the designer reads '{p}', which is {'margin' if w else 'not a word'}: no program may "
                         f"read what the language has not admitted")
    for path, w in CARD_WORDS.items():
        if w["status"] in ("core", "trial") and w["type"] not in ("block",) and not w.get("read_by_other"):
            if not any(path == p or p.startswith(path + ".") for p in read_all):
                fails.append(f"C3 '{path}' is {w['status']} but nothing reads it: a dead word (make it margin, or "
                             f"name its reader in read_by_other)")
    for w in REG["words"]:
        path = w["path"]
        for f in w.get("read_by_other", []):
            text = (ROOT/f).read_text(encoding="utf-8") if (ROOT/f).exists() else ""
            if not re.search(r"\b%s\b" % re.escape(path.split(".")[-1].replace("[]", "")), text):
                fails.append(f"C3 '{path}' names {f} as its reader, and the word does not occur there")

    # C4 one meaning
    rows, base = flips(all_cards)
    for path, r in rows.items():
        w = CARD_WORDS[path]
        if r["tried"] and not (r["changed"] or r["refused"]) and not w.get("silent"):
            fails.append(f"C4 '{path}': flipped {r['tried']} time(s), the grown sheet never changed. It makes no "
                         f"distinction; say why in 'silent' or make it margin")
        if w.get("silent") and r["changed"]:
            fails.append(f"C4 '{path}' is declared silent, yet flipping it changed a sheet")
        if w["status"] == "core" and not w.get("silent") and len(r["on"]) < 2:
            fails.append(f"C4 '{path}' is core, but flipping it changes the sheet of {len(r['on'])} animal(s) {r['on']}: "
                         f"a core word is used by two")
        for s in r["said_wrong"]:
            fails.append(f"C4 '{path}' means two things: {s}")
        if w.get("said_back") and r["changed"] > r["stops"] and not r["said"]:
            fails.append(f"C4 '{path}' is declared said-back, and the sheet never states it")

    misused = {}
    for path, w in CARD_WORDS.items():
        if w["status"] in ("core", "trial") and w["type"] not in ("map", "block"):
            who = sorted({animal(n) for n, c in all_cards.items() for _, _, v in values(c, path) if not type_ok(w["type"], v, c)})
            if who:
                misused[path] = who

    # C5 golden
    gold_file = HERE/"golden.json"
    gold_now = golden(all_cards, base)
    if bless:
        gold_file.write_text(json.dumps(dict(
            note="What every body card grows today (genome/check.py --bless). A change here is a change of the "
                 "language's meaning or of the designer: it must be meant, and reviewed as this diff.",
            cards=gold_now), indent=1) + "\n", encoding="utf-8")
        margin_file.write_text(json.dumps(dict(
            note="Keys the cards write that are not words of the language. No program may read them (check C3). "
                 "This list may only shrink: a new key is registered in words.json or it fails check C1.",
            cards=now_margin), indent=1) + "\n", encoding="utf-8")
    else:
        gold = load(gold_file)["cards"]
        for name, g in gold_now.items():
            old = gold.get(name)
            if old is None:
                fails.append(f"C5 {name}: a new card. Run genome/check.py --bless and commit golden.json")
            elif old != g:
                what = "grows more lines its hand brain lacks" if (g["phantoms"] or 0) > (old["phantoms"] or 0) \
                    else "grows a different sheet"
                fails.append(f"C5 {name} {what} than golden.json records ({old} -> {g}). If meant: --bless, and say "
                             f"in the PR which word or rule changed")

    # C6, C7
    gbad, n_genes = genes()
    fails += [f"C6 {x}" for x in gbad]
    door = front_door()
    if door["wrong_kept"] or door["right_kept"] < REG["checks"]["front_door_right_kept_at_least"]:
        fails.append(f"C7 front door guard: kept {door['right_kept']} of {door['requests']} right genomes and "
                     f"{door['wrong_kept']} of {door['wrong']} wrong ones")

    # the report
    live = [w for w in CARD_WORDS.values() if w["status"] in ("core", "trial") and w["type"] not in ("block", "map")]
    said = [p for p, r in rows.items() if r["said"]]
    report = dict(
        format="genome-conformance", version=1, written_by="genome/check.py",
        words=dict(Counter(f"{w['dialect']}:{w['status']}" for w in REG["words"])),
        cards=len(all_cards), conform=core_cards,
        keys=dict(distinct=len({p for c in all_cards.values() for p in paths(c)}), margin=n_margin,
                  read_by_designer=len({p for v in per.values() for p in v["read"]})),
        flips={p: dict(tried=r["tried"], changed=r["changed"], refused=r["refused"], said_back=r["said"], on=r["on"], examples=r["examples"]) for p, r in rows.items()},
        said_back=dict(words=len(said), of=len(live), not_stated=sorted(p for p, r in rows.items() if r["tried"] and not r["said"])),
        sentences={n: sentence(say_back(b)) for n, b in base.items() if "stopped" not in b},
        golden=gold_now, misused=misused, known_mistakes=mistakes, genes=n_genes, front_door=door,
        overdue=overdue(), notes=notes, fails=fails)
    page = page_data(report, all_cards, now_margin)
    page_file = ROOT/"docs"/"genome"/"data.js"
    if bless:
        page_file.parent.mkdir(exist_ok=True)
        page_file.write_text(page, encoding="utf-8")
    elif not page_file.exists() or page_file.read_text(encoding="utf-8") != page:
        fails.append("C5 docs/genome/data.js is not what the judge finds today: run python genome/check.py --bless")
        report["fails"] = fails
    if report_path:
        Path(report_path).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return report


TITLES = dict(fish="fish", libbug="library bug", pillbug="pillbug", hopper="grasshopper")


def page_data(report, all_cards, margin):
    """What docs/genome/ shows: per animal its words, and every flip with what the sheet says back."""
    animals = []
    for name, title in TITLES.items():
        card = all_cards[name]
        have = sorted({p for p in paths(card) if p in CARD_WORDS and CARD_WORDS[p]["type"] not in ("block", "map", "margin")
                       and CARD_WORDS[p]["status"] != "margin"}, key=list(CARD_WORDS).index)
        flips_here = []
        for path, f in report["flips"].items():
            for ex in f["examples"]:
                if ex["card"] == name:
                    label = path.replace("*", ex["port"]) if ex["port"] else path
                    flips_here.append(dict(path=path, label=label, was=ex["was"], now=ex["now"], result=ex["result"]))
        animals.append(dict(name=name, title=title, sentence=card["sentence"], said=report["sentences"][name],
                            words=[dict(path=p, status=CARD_WORDS[p]["status"], kind=CARD_WORDS[p]["kind"]) for p in have],
                            margin=len(margin[name]), golden=report["golden"][name], flips=flips_here))
    words = {w["path"]: dict(means=w["means"], status=w["status"], kind=w["kind"], type=w["type"], lacks=w.get("lacks"))
             for w in REG["words"] if w["dialect"] == "body-card"}
    out = dict(animals=animals, words=words, kinds=REG["kinds"], pending=REG["pending"], counts=dict(
        words=report["words"], keys=report["keys"], flips=sum(f["tried"] for f in report["flips"].values()),
        flip_words=len(report["flips"]), said_back=report["said_back"]["words"], cards=report["cards"],
        conform=report["conform"], mistakes={k: v for k, v in report["known_mistakes"].items() if k != "rows"},
        wrong_meaning=[r for r in report["known_mistakes"]["rows"] if r["wellformed"]], genes=report["genes"],
        front_door=report["front_door"]))
    return ("// generated by genome/check.py --bless from genome/words.json and the body cards; do not edit\n"
            "window.GENOME_LANGUAGE = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")


def admit(word, report):
    """The growth rule's scorecard (SPEC.md): what a word has, and what it lacks for the next status."""
    hits = [w for w in REG["words"] if w["path"] == word or w["path"].split(".")[-1].replace("[]", "") == word]
    if not hits:
        print(f"'{word}' is not in genome/words.json. Step 1 of the growth rule is its row.")
        return 1
    for w in hits:
        r = report["flips"].get(w["path"], {})
        rows = [
            ("G1 row complete (type, unit, meaning, reader)", all(k in w for k in NEEDED)),
            ("G2 a program reads it", not any(f"'{w['path']}' is" in f and "dead word" in f for f in report["fails"])),
            ("G3 it makes a distinction (a flip changes the sheet, or the judge refuses it)", bool(r.get("changed") or r.get("refused")) if r else None),
            ("G4 one meaning (said back = written, where the sheet states it)", (bool(r.get("said_back")) or None) if r else None),
            ("G5 monotone (cards without it grow what they grew)", not any(f.startswith("C5") for f in report["fails"])),
            ("G6 no phantoms (no more lines a hand brain lacks)", not any("grows more lines" in f for f in report["fails"])),
            ("G7 a rival was run (existing words only)", True if w["since"] == 1 and w["status"] == "core" else bool(w.get("rival"))),
            ("G8 two animals use it (flip changes both)", len(r.get("on", [])) >= 2 if r else None),
            ("G9 one witness was written blind", bool(w.get("blind"))),
        ]
        print(f"\n{w['path']}  [{w['dialect']}, {w['status']}, since {w['since']}]\n  means: {w['means']}")
        for label, ok in rows:
            print(f"  {'yes ' if ok else 'n/a ' if ok is None else 'NO  '} {label}")
        need_trial = all(ok is not False for label, ok in rows[:6])
        need_core = need_trial and all(ok for label, ok in rows[6:])
        verdict = "core" if need_core else "trial" if need_trial else "margin"
        if report["misused"].get(w["path"]) and w["dialect"] == "body-card":
            print(f"  NOTE written with another meaning (not {w['type']}) by: {', '.join(report['misused'][w['path']])}")
        print(f"  verdict by the rule: {verdict}" + (f"   lacks: {w['lacks']}" if w.get("lacks") else "")
              + ("" if verdict == w["status"] or w["status"] == "retired" else f"   (registered as {w['status']})"))
    return 0


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--bless", action="store_true")
    cli.add_argument("--admit")
    cli.add_argument("--census", action="store_true")
    cli.add_argument("--report", default=str(HERE/"results"/"conformance.json"))
    a = cli.parse_args()
    if a.census:
        per, _ = census(cards())
        for name, v in per.items():
            print(f"{name:14} {v['keys']:3} keys, designer reads {len(v['read']):2}"
                  + (f"   (stops: {v['stopped'][:60]})" if v["stopped"] else ""))
        return 0
    (HERE/"results").mkdir(exist_ok=True)
    report = run(bless=a.bless, report_path=a.report)
    if a.admit:
        return admit(a.admit, report)
    k, d, m = report["keys"], report["front_door"], report["known_mistakes"]
    print(f"genome language: {sum(report['words'].values())} words {report['words']}")
    print(f"  cards {report['cards']} ({len(report['conform'])} conform to the core); {k['distinct']} distinct keys, "
          f"{k['read_by_designer']} read by the designer, {k['margin']} margin")
    print(f"  one meaning: {sum(r['tried'] for r in report['flips'].values())} flips over {len(report['flips'])} words; "
          f"said back {report['said_back']['words']} of {report['said_back']['of']} words")
    print(f"  known mistakes: {m['refused']}/{m['malformed']} broken cards refused; wrong-meaning cards pass form "
          f"{m['wrong_meaning_pass_form']}/{m['wrong_meaning']}, change what is said back "
          f"{m['wrong_meaning_said_back_differs']}/{m['wrong_meaning']}")
    print(f"  genes said back: {report['genes']}; front door guard keeps {d['right_kept']}/{d['requests']} right, "
          f"{d['wrong_kept']}/{d['wrong']} wrong")
    for n in report["notes"]:
        print("  note:", n)
    for o in report["overdue"]:
        print("  OVERDUE trial word:", o)
    for f in report["fails"]:
        print("FAIL", f)
    print("genome check:", "ok" if not report["fails"] else f"{len(report['fails'])} failure(s)")
    return 1 if report["fails"] else 0


if __name__ == "__main__":
    sys.exit(main())
