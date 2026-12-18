"""#346. Frozen challenge to the first Seebug confirmation contact."""
import json
from pathlib import Path
from .seebug_truth import initial, example, targets, worker, dna, challenge, walk

HERE = Path(__file__).with_name("genesis_meaning.json")


def run(state, stream, cues, changed, cut=""):
    events = []
    with worker(state) as call:
        for cue in cues:
            reply = call(practice=stream, cue=cue)
            old = int(reply == targets(stream, cue, True)[0])
            primary = int(reply == targets(stream, cue, False)[0]) if cue == "M" and changed else old
            # A second, synthetic outcome after action. No family, answer,
            # test index, intervention or truth flag crosses to the volume.
            second = old if changed == "deceptive" else primary
            extra = {}
            if state["gene"]["inquiry"]["mode"] == "confirm":
                extra["confirm"] = None if cue == cut else second
            info = call(bit=primary, **extra)
            events.append(dict(reply=reply, primary=primary, **extra, verdict=info["verdict"]))
        return call(save=True), events


def read(state, probes):
    with worker(state) as call:
        return call(exam=[dict(stream=s, cues=list("KM")) for s in probes])


def assay(side):
    stream = example(0, side, 2)
    probes = [stream, [4, *stream], example(0, 1-side, 2)]
    frozen = challenge(33804, 31)
    expected = [[targets(s, "M", old)[0] for s in probes] for old in (True, False)]
    original = initial("changed", "search")
    warm, prefix = run(original, stream, "K"*8+"M"*8, None)
    base = read(warm, probes + frozen)
    checked = dict(warm, gene=dna.inquiry(29, "confirm"))
    assert read(checked, probes + frozen) == base
    rows = {}
    for case in ("changed", "deceptive"):
        for arm, cut in (("search", ""), ("intact", ""), ("cut", "M"), ("other", "K")):
            start = warm if arm == "search" else checked
            end, events = run(start, stream, "MMMMMM", case, cut)
            if arm == "intact":
                mid, first = run(start, stream, "MMMM", case)
                resumed, last = run(mid, stream, "MM", case)
                assert resumed == end and first + last == events
                # Restore M after the matched cut from the same boundary.
                cut_mid, _ = run(start, stream, "MMMM", case, "M")
                restored, _ = run(cut_mid, stream, "MM", case)
                restored_answers = read(restored, probes)
            replies = read(end, probes + frozen)
            k_diff = [i for i,(a,b) in enumerate(zip(base,replies)) if a[0]!=b[0]]
            row = dict(events=events, writes=sum(bool((e["verdict"] or {}).get("write")) for e in events),
                       M=[r[1] for r in replies[:3]], K_changed=k_diff,
                       K_key_equal=warm["reader"]["keys"][0]==end["reader"]["keys"][0],
                       K_correct=sum(r[0]==targets(s,"K",True)[0] for r,s in zip(replies[3:],frozen)))
            if arm == "intact":
                row["restored"] = [r[1] for r in restored_answers]
                if not side:
                    row["walk"] = walk(end, 29, True)[::2]
            rows[case+"_"+arm] = row
    if not side:
        baseline_walk = walk(warm,29,True)[::2]
    control = rows["changed_search"]["events"]
    for row in rows.values():
        assert [(e["reply"],e["primary"]) for e in row["events"]] == [(e["reply"],e["primary"]) for e in control]
    return dict(stream=stream, practice=[e["primary"] for e in prefix], probes=probes,
                expected_old=expected[0], expected_new=expected[1], before=base[:3],
                K_walk_before=baseline_walk if not side else None, rows=rows)


if __name__ == "__main__":
    result = [assay(i) for i in (0,1)]
    if HERE.exists():
        assert json.loads(HERE.read_bytes()) == result
    else:
        HERE.write_text(json.dumps(result, indent=1, allow_nan=False)+"\n", encoding="utf8")
    for case in result:
        print(case["practice"], case["expected_old"], case["expected_new"])
        for arm,r in case["rows"].items():
            print(arm, r["writes"], r["M"], r["K_correct"], r["K_changed"], r.get("restored"))
