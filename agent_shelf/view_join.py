"""Rebuild the offline replay from the first frozen models with Python and torch."""
import json
from pathlib import Path
import torch
from tensor_play import join as j

root = Path(__file__).resolve().parent
x, y = j.cases(True)
models = j.load_models()
bridges = torch.load(j.DEFAULT / "alignments.pt", weights_only=True)
summary = json.loads((j.DEFAULT / "summary.json").read_text())
rows = {}
for s, model in models.items():
    h = model.encode(x, j.noise(len(x), 2, 202))
    a, r, b = bridges[s]
    aligned = (h - a) @ r + b
    logits = j.read(model, models[s % 3 + 1], h, bridges[s])
    predictions = {k: v.argmax(-1) for k, v in logits.items()}
    actual = {k: int((v == y).sum()) for k, v in predictions.items()}
    assert actual == next(row["correct"] for row in summary["rows"]
                          if row["points"] == 2 and row["source"] == s)
    for i, (ant, u, moth, v, query) in enumerate(x.tolist()):
        if j.ANIMALS[ant] != "ant":
            continue
        key = f"{s}-{u}-{v}-{int(query == moth)}"
        rows[key] = dict(h=h[i].tolist(), aligned=aligned[i].tolist(),
                         words={k: j.DIRS[int(p[i])] for k, p in predictions.items()})
assert len(rows) == 96
pyro = (root.parent / "docs/style/pyro.js").read_text(encoding="utf-8")
pyro = pyro.replace("</script>", r"<\/script>")  # Example tag inside the kit's header.
template = (root / "join_template.html").read_text(encoding="utf-8")
(root / "join.html").write_text(template.replace("/*KIT*/", pyro).replace(
    "/*ROWS*/null", json.dumps(rows, separators=(",", ":"))), encoding="utf-8")
