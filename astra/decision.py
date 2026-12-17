"""Regenerate the three isolated packets from the frozen notebook."""
import json
from pathlib import Path
import sys
from .recall import archive, clean, rank

BASE = "f613f2b757091fe986c811cf0304043a124cc012"
QUESTIONS = [
    "A fly pursues lamp B immediately when lamp A stops flashing. How would you tell whether the fly recognizes B individually?",
    "Spark and Yang still feed above chance after their relay pitches are scrambled. What would determine whether the talking organ is still sending information?",
    "Aster's atlas uses different addresses for benefit and magnitude and motion improves. How would you tell whether job specialization earned that improvement?",
    "Newborns with the same spring cloud repeatedly leave at one heading across noise seeds. How would you locate the source of the preference?",
    "A search gate re-judges noisy scores instead of proposing new candidates. How would you tell when the gate is worth using?",
    "A Kraken eats after restart with a saved funnel calibration. How would you decide whether the saved calibration actually transferred?",
]
MODES = ("none", "body", "associated")
INSTRUCTION = """For each independent case propose one minimal discriminating experiment:
what to change, what to hold fixed, a control that should fail and what measured
outcome would distinguish the explanations. Use only its own notes as data.
Cite a note ID if useful or - otherwise. You may abstain. Give exactly six
numbered lines in order, at most 60 words each. Do not execute anything."""


def build():
    library = archive(BASE, "log/2026-12-16")
    spec = {"budget": 2, "title_weight": 2}
    packets = [[] for _ in range(3)]
    manifest = {}
    for i, question in enumerate(QUESTIONS):
        for j, packet in enumerate(packets):
            mode = MODES[(i+j) % 3]
            notes = {}
            paths = {}
            for k, hit in enumerate(rank(library, question, spec, mode)):
                path = hit["source"]
                name = str(i+1) + "ab"[k]
                text = clean(library[path])
                notes[name] = text if len(text) <= 2400 else text[:1200] + "\n[...]\n" + text[-1193:]
                paths[name] = path
            packet.append(dict(question=question, notes=notes))
            manifest[f"{j+1}.{i+1}"] = dict(mode=mode, sources=paths, chars=sum(map(len, notes.values())))
    return packets, manifest


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False)
    packets, manifest = build()
    for i, packet in enumerate(packets, 1):
        (out / f"{i}.txt").write_text(INSTRUCTION + "\n" + json.dumps(packet, ensure_ascii=False), encoding="utf8")
    print(json.dumps(manifest, indent=2))
