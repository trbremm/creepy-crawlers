"""Read a body's causal chain backwards: want lines from `moved_by` and `keep` (autobrain/causal/GRAMMAR.md).

Owner 2026-12-14: `RESEARCH: How to make the compiler and genome more powerful?` Session claude:kvy6fl.
Nothing is trained. Three rules, and nothing else:

  C1 entry   A need enters the chain at its sense. A ring sense is first read as a direction (`locate`, as the
             fish's rule G1 does); the arrow it gives is the want on that sense. `keep <sense> at <target>` on any
             other sense makes that sense a rung of its own.
  C2 rung    Every link "X is moved by sense M" is inverted by one line at M:
                 want(M) = every want that reaches M  -  M        (verb `add`; the minus is a half-turn seam, L06)
             One line per rung, however many wants reach it. A rung from which no action can be reached is not
             grown (a want nobody can act on).
  C3 muscle  Every rung moved by actions hands its want to them in one `relay` line.
  C4 order   If any need says `after`, one `sequence` line reads every `done_when` sense and writes `mode`.

`grow(card, overlay)` returns lines {want, does, senses, acts}; `flat=True` is the control: the same needs with
the chain collapsed, so every entry writes straight to the actions it can reach.
"""
from collections import OrderedDict


def links(overlay):
    return {s: [dict(by=x["by"], part=x.get("part", "all"), through=x.get("through", "all")) for x in ls]
            for s, ls in overlay.get("moved_by", {}).items()}


def reaches_action(sense, mv, actions, seen=()):
    for x in mv.get(sense, []):
        if x["by"] in actions:
            return True
        if x["by"] not in seen and reaches_action(x["by"], mv, actions, seen + (sense,)):
            return True
    return False


def reachable_actions(sense, mv, actions, seen=()):
    out = []
    for x in mv.get(sense, []):
        if x["by"] in actions:
            out.append(x["by"])
        elif x["by"] not in seen:
            out += reachable_actions(x["by"], mv, actions, seen + (sense,))
    return list(OrderedDict.fromkeys(out))


def grow(card, overlay, flat=False, skip_needs=()):
    """Lines grown from the overlay's needs and chain. skip_needs: needs another designer already served."""
    name, senses, actions = card["name"], card["senses"], card["actions"]
    mv = links(overlay)
    lines, trace = [], []
    wants = OrderedDict()      # rung sense -> list of ports that carry a want onto it
    targets = {}               # rung sense -> keep targets (numbers stay parameters; senses are read)
    own_rung = set()           # rungs that exist because a need keeps that very sense

    def line(scope, lid, does, ins, outs, **extra):
        lines.append(dict(want=f"/{name}/{scope}/{lid}", does=does, senses=list(ins), acts=list(outs), **extra))

    for need in overlay.get("needs", []):
        if need["what"] in skip_needs:
            continue
        sense = need.get("keep") or (need.get("sensed_by") if need.get("approach") is True else None)
        if sense is None or sense not in senses:
            trace.append(f"need {need['what']!r}: no rule (neither approach nor keep on a sense of the card)")
            continue
        also = [s for s in need.get("also_sensed_by", []) if s in senses]
        for s in [sense] + also:
            at = need.get("at")
            if senses[s].get("code") == "ring":                                  # C1: a ring is read as a direction
                e = f"e_{s}"
                if not any(l["acts"] == [e] for l in lines):
                    line("head", f"locate_{s}", "locate", [s], [e])
                if e not in wants.setdefault(("entry", s), []):
                    wants[("entry", s)].append(e)
            else:                                                                # C1: the sense is its own rung
                own_rung.add(s)
                wants.setdefault(("rung", s), [])
                if isinstance(at, str):
                    targets.setdefault(s, []).append(at)
                elif isinstance(at, dict) and "need" in at:
                    targets.setdefault(s, []).append("m_" + at["need"].replace(" ", "_"))
                elif need.get("approach") is True:
                    pass                                                         # the sense already is the error
            trace.append(f"need {need['what']!r} enters at {s}")

    if flat:                                                                     # control: no chain
        for (kind, s), ws in wants.items():
            acts = reachable_actions(s, mv, actions)
            if kind == "rung":
                line("body", f"keep_{s}", "add", targets.get(s, []) + [s], [f"w_{s}"])
                ws = [f"w_{s}"]
            if acts:
                line("body", f"drive_{s}", "relay", ws, acts)
        return _order(overlay, senses, lines, line), trace

    # C2: walk down the chain, breadth first, one rung per sense
    order, incoming = [], OrderedDict()
    queue = []
    for (kind, s), ws in wants.items():
        if kind == "rung":
            incoming.setdefault(s, [])
            queue.append(s)
        else:
            for x in mv.get(s, []):
                if x["by"] in senses and reaches_action(x["by"], mv, actions):
                    incoming.setdefault(x["by"], [])
                    incoming[x["by"]] += [w for w in ws if w not in incoming[x["by"]]]
                    queue.append(x["by"])
            direct = [x["by"] for x in mv.get(s, []) if x["by"] in actions]
            if direct:
                line("body", f"drive_{s}", "relay", ws, direct)
    seen, above = [], {}                       # above[s]: rungs whose want reaches s (so a link back up is not grown)
    while queue:
        s = queue.pop(0)
        if s in seen:
            continue
        seen.append(s)
        above.setdefault(s, set())
        for x in mv.get(s, []):
            m = x["by"]
            if m not in senses or m == s or m in above[s] or not reaches_action(m, mv, actions):
                continue
            incoming.setdefault(m, [])
            if f"w_{s}" not in incoming[m]:
                incoming[m].append(f"w_{s}")
            above.setdefault(m, set()).update(above[s] | {s})
            for d in [d for d, ups in above.items() if m in ups]:      # everything below m is below s too
                above[d].update(above[m])
            queue.append(m)
    seen.sort(key=lambda r: len(above[r]))      # a rung after the rungs that feed it
    for s in seen:
        if not (reaches_action(s, mv, actions)):
            trace.append(f"rung {s}: no action can be reached from it, not grown")
            continue
        line("body", f"rung_{s}", "add", incoming.get(s, []) + targets.get(s, []) + [s], [f"w_{s}"])
        direct = list(OrderedDict.fromkeys(x["by"] for x in mv.get(s, []) if x["by"] in actions))
        if direct:                                                               # C3
            line("body", f"drive_{s}", "relay", [f"w_{s}"], direct)
    return _order(overlay, senses, lines, line), trace


def _order(overlay, senses, lines, line):
    needs = overlay.get("needs", [])
    if any("after" in n for n in needs):                                         # C4
        done = list(OrderedDict.fromkeys(n["done_when"] for n in needs if n.get("done_when") in senses))
        line("head", "sequence", "sequence", done, ["mode"])
    return lines
