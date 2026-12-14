"""How many hand lines of the six new bestiary creatures grow back with `moved_by` and `keep`.

    python autobrain/causal/regrow.py        # -> autobrain/causal/results/regrow.json, a table on stdout

Arms, per creature (card autobrain/bodies/<name>.body.json, hand reference <name>.hand.json):
  before   the designer as merged (autobrain/design.py + gaits.py) on the truthful card      (bestiary/grow.py)
  chain    before + the lines rules.py grows from the blind overlay (overlays/<name>.overlay.json)
  flat     control: the same overlay with the chain collapsed (every need writes straight to its actions)

A grown line MATCHES a hand line when the verb is the same and the set of card ports it touches (senses and
actions named on the card; internal port names are ignored) is the same. WIRING ONLY: same card ports, other verb.
Each hand line and each grown line is used once. Fixed before the run: log 2026-12-14 02:45.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"autobrain"))
sys.path.insert(0, str(ROOT/"bestiary"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import grow as B          # noqa: E402  bestiary/grow.py
import rules              # noqa: E402

HERE = Path(__file__).resolve().parent
NEW = ["hopper", "spider", "fly", "bolt", "biped", "tentacle"]


def card_ports(line, card):
    names = set(card["senses"]) | set(card["actions"])
    return frozenset(p for p in list(line["senses"]) + list(line["acts"]) if p in names)


def match(grown, hand, card):
    """One-to-one: first verb and card ports, then card ports only. Returns per hand line 2, 1 or 0, and leftovers."""
    free = list(range(len(grown)))
    marks, pair = [0]*len(hand), {}
    for level, same_verb in ((2, True), (1, False)):
        for i, h in enumerate(hand):
            if marks[i]:
                continue
            hp = card_ports(h, card)
            for j in free:
                g = grown[j]
                if not hp:                    # a line that touches no card port: only the old exact rule can tell
                    ok = same_verb and (g["does"], g["senses"], g["acts"]) == (h["does"], h["senses"], h["acts"])
                else:
                    ok = card_ports(g, card) == hp and ((g["does"] == h["does"]) == same_verb)
                if ok:
                    marks[i], pair[i] = level, j
                    free.remove(j)
                    break
    # who feeds whom, among matched pairs
    feeds = lambda a, b: any(p in b["senses"] for p in a["acts"])   # noqa: E731
    edges = kept = 0
    for i in pair:
        for k in pair:
            if i != k and feeds(hand[i], hand[k]):
                edges += 1
                kept += feeds(grown[pair[i]], grown[pair[k]])
    hv, gv = Counter(h["does"] for h in hand), Counter(g["does"] for g in grown)
    return dict(grown=len(grown), match=marks.count(2), wiring_only=marks.count(1), by_verb=sum((hv & gv).values()),
                unmatched_grown=len(free), feed_edges=edges, feed_edges_kept=kept, marks=marks,
                extra=[grown[j]["want"] for j in free])


def before_lines(card):
    grown, stopped = B.grow(card)
    if grown is None:
        return [], stopped
    return [dict(want=w, does=v, senses=list(s), acts=list(a)) for w, (v, s, a) in grown.items()], None


def main():
    rows = []
    for name in NEW:
        card = json.loads((B.BODIES/f"{name}.body.json").read_text(encoding="utf-8"))
        hand = json.loads((B.BODIES/f"{name}.hand.json").read_text(encoding="utf-8"))["lines"]
        overlay = json.loads((HERE/"overlays"/f"{name}.overlay.json").read_text(encoding="utf-8"))
        base, stopped = before_lines(card)
        # needs the merged designer already served (approach on a mirror pair or a directional ring of a walker)
        served = [n["what"] for n in overlay["needs"] if base and n.get("approach") is True
                  and any(n.get("sensed_by") in l["senses"] for l in base)]
        row = dict(name=name, hand_lines=len(hand), designer_stopped=stopped,
                   overlay=dict(links=sum(len(v) for v in overlay["moved_by"].values()), needs=len(overlay["needs"]),
                                keep=sum("keep" in n for n in overlay["needs"]),
                                after=sum("after" in n for n in overlay["needs"]),
                                cannot_say=len(overlay.get("cannot_say", []))))
        row["before"] = match(base, hand, card)
        for arm, flat in (("chain", False), ("flat", True)):
            lines, trace = rules.grow(card, overlay, flat=flat, skip_needs=served)
            row[arm] = match(base + lines, hand, card)
            row[arm]["lines"] = [dict(want=l["want"], does=l["does"], senses=l["senses"], acts=l["acts"]) for l in lines]
            row[arm]["trace"] = trace
        row["hand"] = [dict(want=h["want"], does=h["does"], mark=m) for h, m in zip(hand, row["chain"]["marks"])]
        rows.append(row)
        print(f"{name:9} hand {len(hand):2} | before {row['before']['match']}+{row['before']['wiring_only']} "
              f"| chain {row['chain']['match']}+{row['chain']['wiring_only']} (grew {row['chain']['grown']}, "
              f"unmatched {row['chain']['unmatched_grown']}, feeds {row['chain']['feed_edges_kept']}/{row['chain']['feed_edges']}) "
              f"| flat {row['flat']['match']}+{row['flat']['wiring_only']} (unmatched {row['flat']['unmatched_grown']})")
    tot = {arm: {k: sum(r[arm][k] for r in rows) for k in ("grown", "match", "wiring_only", "by_verb", "unmatched_grown",
                                                         "feed_edges", "feed_edges_kept")}
           for arm in ("before", "chain", "flat")}
    tot["hand_lines"] = sum(r["hand_lines"] for r in rows)
    tot["overlay_links"] = sum(r["overlay"]["links"] for r in rows)
    tot["overlay_needs"] = sum(r["overlay"]["needs"] for r in rows)
    print(json.dumps(tot))
    out = dict(format="causal-regrow", written_by="claude:kvy6fl", totals=tot, creatures=rows)
    (HERE/"results"/"regrow.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
