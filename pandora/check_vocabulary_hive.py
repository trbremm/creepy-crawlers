"""Paired advisory prompt check using temporary words and the installed local dish."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import hive, vocabulary
from .lexicon import Shelf


def check():
    vocabulary.locate()
    role = "Answer using the supplied glossary. Give only the definition or UNKNOWN if absent."
    prompt = "What does nembit mean?"
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"terms.db"
        shelf = Shelf(path)
        case = []
        def probe(name):
            suffix = vocabulary.advisory(vocabulary.context(prompt,shelf=Shelf(path)))
            result = hive.consult(role,prompt+suffix,18)
            case.append(dict(test=name,answer=result,context=suffix))
            print(json.dumps(case[-1]),flush=True)
        a = vocabulary.observe("nembit means a flexible hinge","agent:fixture",shelf=shelf)
        probe("pending")
        shelf.approve("pandora",a)
        probe("approved")
        shelf.forget("pandora",a)
        b = vocabulary.observe("nembit means a blue filter","agent:fixture",shelf=shelf)
        shelf.approve("pandora",b)
        probe("changed")
        shelf.forget("pandora",b)
        probe("removed")
        assert case[0]["context"]==case[-1]["context"]==""
        return case


if __name__=="__main__":
    check()
