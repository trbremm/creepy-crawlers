"""Replay a synthetic hormonal perturbation on Quill's live action fields."""
from pathlib import Path
import json
from mendel import quill
from .dreamscape import put
from .hive_school import call


def study(card):
    return call(["node", "--permission", "--allow-fs-read=docs", "--allow-fs-read=volumes",
                 "--allow-fs-read=pandora/quill_glands.mjs", "pandora/quill_glands.mjs"],
                quill.develop_endocrine(card))


def summary(data):
    rows=data["results"]
    contests = [[r["scent"], r["side"], *[r[k]["trace"][10] for k in
             ("live","off","mean","fixed","swap","noTrail")], r["live"]["escape"]] for r in rows]
    pairs=data["history"]["paired"]
    return dict(columns="scent pole live off mean fixed swap noTrail escapeDelay".split(),
                contests=contests,
                learned_choice_changes=sum(a!=b for row in pairs for a,b in
                    zip(row["rise"]["trace"],row["relief"]["trace"])),
                max_margin_change=max(abs(a-b) for row in pairs for a,b in
                    zip(row["rise"]["margin"],row["relief"]["margin"])))


def grow(request,out):
    path=Path(out)
    path.mkdir(parents=True,exist_ok=False)
    put(path/"request.json",json.dumps(dict(request=request,operation="pandora/quill_glands.py")))
    card=quill.endocrine()
    put(path/"genome.json",json.dumps(card))
    rows=study(card)
    put(path/"results.json",json.dumps(rows))
    return summary(rows)


def verify(folder):
    path=Path(folder)
    rows=study(json.loads((path/"genome.json").read_bytes()))
    if rows!=json.loads((path/"results.json").read_bytes()):
        raise ValueError("Gland replay diverged")
    return summary(rows)
