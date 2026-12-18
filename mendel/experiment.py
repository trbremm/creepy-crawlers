"""Versioned experiment descriptions. These never enter the creature interpreter."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# Trusted adapters own executable code. A research record cannot supply script or HTML.
PORTS = {
    "record": {},
    "research": {},
    "highlife": {"seed": (11,), "speed": range(1,9), "instant": range(1,13)},
    "clock": {"cells": range(4, 17, 2), "slow": (True, False), "speed": range(1, 13)},
    "heading": {"dial": range(360), "move": range(360), "secs": range(9), "after": range(21)},
}
TEXT = ("title", "question", "mechanism", "try", "observe", "prediction",
        "control", "procedure", "limits", "status")
KEYS = {"version", "id", "phase", "instrument", "initial", "sources", "related",
        "parts", "claims", "source_revision", *TEXT}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(v):
    return isinstance(v, str) and bool(v.strip()) and "\0" not in v


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate field {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


FORMS = frozenset("fly fish spider bug shell hopper octopus sphere web lamp waves cells cell book".split())
RELATIONS = frozenset("approach compare exchange connect orbit orient".split())


def graphics(g):
    b = g.get("graphics")
    require(isinstance(b,dict) and set(b)=={"subject","relation","partner","alt"},
            "graphics needs subject, relation, partner and alt")
    for field,options in (("subject",FORMS),("partner",FORMS),("relation",RELATIONS)):
        v = b[field]
        require(string(v) and v in options or (g["phase"]=="draft" and v==""),
                "unsupported graphics "+field)
    alt = b["alt"]
    require(isinstance(alt,str) and len(alt)<=240 and (alt.isprintable() or not alt)
            and (g["phase"]=="draft" or string(alt)), "invalid graphics alt")


def draft(key, title, source):
    return dict.fromkeys(TEXT, "") | dict(version=1, id=key, phase="draft", title=title,
        instrument="record", initial={}, graphics=dict(subject="",relation="",partner="",alt=""),
        source_revision="main", sources=[source], related=[], parts=[], claims=[])


def validate(g, key, root=ROOT, *, lessons=None):
    require(isinstance(g, dict), "expected experiment")
    if g.get("instrument")=="site":
        require(set(g)==KEYS, "unexpected or missing site fields")
    else:
        require(set(g)==KEYS | {"graphics"}, "unexpected or missing fields including graphics")
        brief = g["graphics"]
        if isinstance(brief, dict) and set(brief)=={"sentence"}:
            from bodygen.brief import describe
            result = describe(root, {key:brief["sentence"]})
            require(not result["questions"], " ".join(result["questions"]))
            answer = result["answers"][key]
            g = dict(g, graphics=answer["graphics"])
            if lessons is not None:
                lessons[key] = answer["examples"]
        graphics(g)
    require(type(g["version"]) is int and g["version"] == 1, "unsupported version")
    require(SLUG.fullmatch(key) and key == g["id"] and key != "index", "invalid id or filename")
    require(g["phase"] in ("draft", "ship"), "expected draft or ship")
    require(string(g["title"]), "missing title")
    for field in ("sources", "parts", "related", "claims"):
        require(isinstance(g[field], list), f"{field} must be a list")
    require(string(g["source_revision"]) and re.fullmatch(r"main|[a-f0-9]{40}", g["source_revision"]),
            "source_revision must be main or a full commit")
    require(g["sources"], "missing sources")
    for s in g["sources"]:
        require(string(s) and re.fullmatch(r"[\w./-]+\.(md|json|py|js|mjs|cjs|txt)", s)
                and all(part and not part.startswith(".") for part in s.split("/"))
                and (root / s).resolve().is_relative_to(root.resolve()) and (root / s).is_file(),
                f"missing or invalid source {s}")
    require(all(string(x) and SLUG.fullmatch(x) and x != key for x in g["related"]), "invalid relation")
    require(len(set(g["related"])) == len(g["related"]), "duplicate relation")
    require(all(string(p) for p in g["parts"]), "invalid part")
    for row in g["claims"]:
        require(isinstance(row, list) and len(row) == 3 and all(map(string, row)),
                "expected [observation, result, scope]")
    instrument = g["instrument"]
    if instrument == "site":
        # A page binding may only name its registered, already reviewed instrument.
        owner = load(root/"argiope/site.json")["instruments"].get(key)
        require(string(owner) and g["initial"] == {"page": owner} and
                f"experiments/site/{key}.json" in g["sources"], "invalid page binding")
        ports = {"page": (owner,)}
    else:
        require(string(instrument) and instrument in PORTS, "unknown instrument")
        ports = PORTS[instrument]
    values = g["initial"]
    require(isinstance(values, dict) and set(values) == set(ports), "wrong initial controls")
    for name, options in ports.items():
        require(type(values[name]) is type(options[0]) and values[name] in options, f"invalid {name}")
    if g["phase"] == "ship":
        for field in TEXT:
            require(string(g[field]), f"missing {field}")
        require(g["claims"] and g["parts"], "provide observations and parts")
        require(g["status"] in ("lead", "comparison", "inconclusive", "demonstration"), "invalid status")
    return g
