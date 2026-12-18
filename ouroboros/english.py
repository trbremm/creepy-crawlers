"""Run python -m ouroboros.english from the root. No personal data."""
import json
import subprocess
from pandora.genesis import layout, dna, ROOT


def birth(seed):
    rows, card = layout(seed)
    mesh = dna.grow(card)
    dna.audit(card, mesh)
    families = json.loads((ROOT / "genesis/slice.json").read_bytes())["families"]
    names = {m["id"]: m["lemma"].replace("_", " ").lower()
             for f in families for m in f["members"]}
    return dict(mesh=mesh, words=[dict(**r, word=names[r["node"]]) for r in rows])


if __name__ == "__main__":
    for seed in (11, 29, 47):
        board = birth(seed)
        def run(op, **packet):
            raw = subprocess.check_output(["node", "ouroboros/english.mjs", op],
                cwd=ROOT, input=json.dumps(dict(**board, **packet)).encode())
            return json.loads(raw)
        for planes, indexed in [(4,True),(1,False),(4,False)]:
            board.update(indexed=indexed)
            saved = run("train", planes=planes)
            print(json.dumps(dict(seed=seed, planes=planes, indexed=indexed, results=run("exam", planes=planes, **saved))))
