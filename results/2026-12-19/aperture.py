"""Frozen cone crossover for #812. Run python -B -m results.2026-12-19.aperture."""
import json
from pathlib import Path
from mendel import curved_inquiry as dna
from pandora.curved_inquiry import BOOK, digest, run, score

HERE = Path(__file__).parent
REFERENCE = HERE.parent / "2026-12-18/1858-curved-inquiry.json"
PATHS = [list(range(4)) for _ in BOOK]


def paired(ref):
    seed, trained = ref["seed"], ref["cone"]
    boards = {a: dna.grow(dna.write(seed, a, 31)) for a in (25, 50)}
    assert dict(boards[25], growth=boards[50]["growth"]) == boards[50]
    assert dict(boards[25]["growth"], cone=50) == boards[50]["growth"]
    state = run(boards[trained], [dict(lessons=24000)])[0]["state"]
    fingerprint = digest({k: v for k, v in state.items() if k != "episodes"})
    assert fingerprint == ref["digest"], (seed, trained, fingerprint, ref["digest"])
    root = state["nodes"][0]
    assert root["children"] == [1, 2]
    record = dict(seed=seed, trained=trained, digest=fingerprint,
                  angle=root["angle"], rest=root["rest"], exams={})
    rested = json.loads(json.dumps(state))
    for node in rested["nodes"]:
        node["angle"] = node["rest"]
    for cone, board in boards.items():
        jobs = dict(live=dict(saved=state), straight=dict(saved=state, opts=dict(straight=True)),
                    flat=dict(saved=state, opts=dict(flat=True)), deaf=dict(saved=state, cut=dict(deaf=True)),
                    rested=dict(saved=rested), noise=dict(saved=state, noise=.03),
                    matched=dict(saved=state, schedules=PATHS))
        outputs = dict(zip(jobs, run(board, list(jobs.values())), strict=True))
        assert run(board, [jobs["matched"]])[0] == outputs["matched"]
        exam = {}
        for arm, out in outputs.items():
            rows = out["rows"]
            if cone == trained and arm != "matched":
                assert rows == ref["rows"][arm] and out["audit"] == ref["audits"][arm]
            links = out["audit"]["root"]
            exam[arm] = dict(root=links, both_missing=links == [-1, -1],
                             correct=score(rows, BOOK)["correct"], reports=[r for _, r in rows])
        assert exam["straight"]["root"] == [1, 2]
        paths = [p for p, _ in outputs["matched"]["rows"]]
        assert paths == PATHS and exam["matched"]["root"] == exam["live"]["root"]
        exam["matched"]["sum_v2"] = [sum((1 + int(w[i]))**2 for i in p)
                                    for w, p in zip(BOOK, paths, strict=True)]
        record["exams"][cone] = exam
    assert record["exams"][25]["matched"]["sum_v2"] == record["exams"][50]["matched"]["sum_v2"]
    return record


if __name__ == "__main__":
    results = []
    for ref in json.loads(REFERENCE.read_bytes()):
        if ref["capacity"] != 31:
            continue
        row = paired(ref)
        results.append(row)
        print(row["seed"], row["trained"], row["angle"],
              [(e["matched"]["root"], e["live"]["correct"], e["matched"]["correct"])
               for e in row["exams"].values()], flush=True)
    assert sorted((r["seed"], r["trained"]) for r in results) == [
        (s, a) for s in (11, 29, 47) for a in (25, 50)]
    text = json.dumps(results, indent=2) + "\n"
    dest = HERE / "aperture.json"
    if dest.exists():
        assert dest.read_text(encoding="utf-8") == text
    else:
        dest.write_text(text, encoding="utf-8")
