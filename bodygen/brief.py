"""Bind two known forms from reviewed study examples. No free prose or execution."""
import re
from mendel.experiment import FORMS, SLUG, graphics, load, require

PAIR = re.compile(r"(?:(?:the|an?) )?([a-z]+) ([a-z]+(?: [a-z]+){0,9}?) (?:(?:the|an?) )?([a-z]+)\.?")


def split(sentence):
    require(isinstance(sentence, str) and 0 < len(sentence) <= 240
            and sentence.isascii() and sentence.isprintable(), "Expected one short English caption")
    match = PAIR.fullmatch(" ".join(sentence.lower().split()))
    require(match, "Give two forms with one relationship between them")
    left, phrase, right = match.groups()
    for form in (left, right):
        require(form in FORMS, f"Which supported form represents '{form}'?")
    return left, phrase, right


def examples(root):
    path = root / "argiope/phrases.json"
    if not path.exists():
        return {}
    rows = load(path)
    require(isinstance(rows, dict), "Expected named drawing examples")
    index = {}
    for key, row in sorted(rows.items()):
        require(SLUG.fullmatch(key) and isinstance(row, dict) and set(row)=={"study","sentence"},
                "Invalid drawing example " + key)
        study = row["study"]
        require(isinstance(study, str) and SLUG.fullmatch(study), "Invalid teaching study")
        source = root / "experiments" / (study + ".json")
        require(source.is_file(), "Missing teaching study " + study)
        g = load(source)
        require(g.get("id")==study and g.get("phase")=="ship", "Expected shipped study " + study)
        graphics(g)  # Only explicit briefs can teach. Never follow another sentence.
        b = g["graphics"]
        left, phrase, right = split(row["sentence"])
        require(left != right and {left,right} == {b["subject"],b["partner"]},
                "Need two distinct matching forms for " + key)
        rule = (b["relation"], left != b["subject"])
        index.setdefault(phrase, {}).setdefault(rule, []).append(dict(id=key, **row))
    return index


def describe(root, requests):
    """Keep request identities. Ask once per unresolved relationship."""
    index = examples(root)
    answers, questions = {}, {}
    for key, sentence in requests.items():
        try:
            a, phrase, b = split(sentence)
        except ValueError as exc:
            questions.setdefault(str(exc), []).append(key)
            continue
        choices = index.get(phrase, {})
        if len(choices) != 1:
            names = sorted(ex["id"] for rows in choices.values() for ex in rows)
            prompt = (f"Resolve conflicting examples {names} for '{phrase}'" if choices else
                      f"For 'A {phrase} B', which relation applies and which form is the subject?")
            questions.setdefault(prompt, []).append(key)
            continue
        (relation, reverse), evidence = next(iter(choices.items()))
        subject, partner = (b,a) if reverse else (a,b)
        brief = dict(subject=subject, relation=relation, partner=partner, alt=sentence)
        graphics(dict(phase="ship", graphics=brief))
        answers[key] = dict(graphics=brief, examples=evidence)
    return dict(answers=answers, questions=questions)
