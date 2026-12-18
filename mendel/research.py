"""Data-only genome for the research library, separate from developmental genomes."""
import re
from .experiment import SLUG, require, string


def explanation(why, check):
    for text in (why, check):
        require(string(text) and len(set(text.casefold().split())) >= 5 and
                not re.search(r"\b(todo|tbd|fixme|placeholder)\b", text, re.I),
                "Librarian needs a specific reason and a separate comparison or control")
    require(why.casefold().strip() != check.casefold().strip(), "repeated comparison")


def validate(genes, body):
    """Compile symmetric questions. Preserve the author's directional references."""
    require(isinstance(body, dict) and set(body) == {"version","kind","layers","groups"}
            and type(body["version"]) is int and body["version"] == 1
            and body["kind"] == "research-body"
            and body["layers"] == ["studies","contacts","comparisons"], "invalid research body")
    groups = body["groups"]
    require(isinstance(groups, list) and genes, "missing Librarian comparisons")
    links = {k: [] for k in genes}
    seen = set()
    names = set()
    for group in groups:
        require(isinstance(group, dict) and set(group) == {"id", "members", "question", "check"},
                "invalid Librarian comparison")
        name = group["id"]
        require(string(name) and SLUG.fullmatch(name) and name not in names, "invalid or repeated group ID")
        names.add(name)
        members = group["members"]
        require(isinstance(members, list) and 2 <= len(members) <= 6 and
                all(string(m) for m in members) and len(set(members)) == len(members),
                f"need two to six distinct studies in relation {members}")
        explanation(group["question"], group["check"])
        require(not set(members) - genes.keys(), f"missing or draft relation {set(members)-genes.keys()}")
        identity = (frozenset(members), group["question"].casefold())
        require(identity not in seen, "duplicate comparison")
        seen.add(identity)
        for key in members:
            links[key].append(group)
    missing = sorted(k for k in links if not links[k])
    require(not missing, f"Librarian needs comparisons in argiope/research-body.json for {missing}")
    return links
