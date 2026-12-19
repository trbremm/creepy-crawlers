"""Board #843. Keep the stream fixed and fork only the evidence."""
import json
from pandora import seebug_truth as s

rows = json.loads((s.ROOT / "paths.json").read_bytes())
assert len(rows) == 16
for arm in ("changed", "scout", "burst", "zero"):
    print("archived", arm, sum(r[arm]["answers"][0] == r["new"] for r in rows), "/16")

for depth in (2, 3):
    stream = s.example(0, 0, depth)
    row, = (r for r in rows if r["stream"] == stream)
    warm, prefix = s.encounter(s.initial("changed", "search"), "stable", 0, 8, stream)
    assert prefix == row["prefix"] and all(e["real"] for e in prefix)
    before = s.responses(warm, [stream])[0][0]
    assert before == row["old"] != row["new"]
    print(stream, "prefix minimum confidence", min(e["confidence"] for e in prefix))
    ends = {}
    for case in ("changed", "scout", "burst", "zero", "deceptive"):
        state = warm if case != "scout" else dict(warm, gene=s.dna.inquiry(29, "scout"))
        end, events = s.encounter(state, "changed" if case == "scout" else case, 0, 12, stream)
        ends[case] = end
        answer = s.responses(end, [stream])[0][0]
        if case in row:
            assert events == row[case]["events"]
            assert answer == row[case]["answers"][0]
        assert warm["reader"]["keys"][0] == end["reader"]["keys"][0]
        writes = [i for i, e in enumerate(events, 1) if (e["decision"] or {}).get("write")]
        truth = row["new"] if case in ("changed", "scout") else row["old"]
        print(case, "writes", writes, "new", answer == row["new"], "correct", answer == truth,
              "feedback errors", sum(e["feedback"] != e["real"] for e in events), flush=True)
    print("identical changed and deceptive states", ends["changed"] == ends["deceptive"])
