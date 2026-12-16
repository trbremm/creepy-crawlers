"""Build the blind say-back packets: each past RESEARCH result entry with the
owner's question removed. A reader who sees only packet N writes the question back.

    python results/research_shortcut/sayback_prep.py OUTDIR
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
qs = json.loads((Path(__file__).parent / "questions.json").read_text())
STRIP = re.compile(r"RESEARCH:|^\s*Owner\b|\bowner'?s? (question|message|brief|ask)|\bOwner \(?\d|asked", re.I)
for q in qs:
    t = (ROOT / "log" / q["result"]).read_text(encoding="utf-8")
    kept, dropped = [], 0
    for para in re.split(r"\n\s*\n", t):
        if STRIP.search(para) and len(para) < 1500 or para.lstrip().startswith("<!--"):
            dropped += 1; continue
        kept.append(para)
    body = "\n\n".join(kept)
    words = body.split()
    if len(words) > 1500: body = " ".join(words[:1500]) + "\n[cut at 1500 words]"
    (out / f"{q['id']}.md").write_text(body, encoding="utf-8")
    print(q["id"], len(words), "words, paragraphs dropped:", dropped)
