"""Personal Dreamscape curricula. DNA describes the world, never a motor policy."""
import hashlib
import json
import math
from pathlib import Path
import os
import time

BRAINS = ("lumen", "lumen_peer", "lumen_third", "aurora", "yang", "yin", "soft", "firm",
          "aster", "aster_timing", "aster_glands", "aster_resonance")
VERSION = "dream-dna-2"


def arguments(p):
    p.add_argument("brain", choices=BRAINS)
    p.add_argument("folder", type=Path, help="private run folder, reuse to continue")
    p.add_argument("--from", dest="source", type=Path, help="copy one member of a Dreamscape checkpoint")
    p.add_argument("--seed", type=int, default=5121)
    duration = p.add_mutually_exclusive_group()
    duration.add_argument("--rounds", type=int, help="additional lessons, default one")
    duration.add_argument("--hours", type=float, help="continue until a time limit at a room boundary")
    from .dream_genome import CUES
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--challenge", choices=sorted(CUES), help="test a chosen fourth lesson instead of rotating")
    mode.add_argument("--no-research", action="store_true", help="run just the original three lessons")
    p.add_argument("--fixed", action="store_true", help="disable selection, carry the standard full lesson")
    p.add_argument("--verify", action="store_true", help="rebuild the last choice and next state from its start")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def recipe(mask, offset=(0, 0), position=(.15, .115), grip=None):
    return dict(mask=mask, offset=list(offset), position=list(position), gripOffset=list(grip or offset))


def generate(row, proposed, previous):
    # Reuse the school's translated patch if grip existed only on paper.
    x = math.pi/2/(54-12*12/51)
    position = [.036, .036] if row["stalls"] > 12 else [.15, .115]
    offset = previous["offset"] if previous else [0, 0]
    shift = [round((offset[0]+.013+row["places"]*.001) % .10, 6),
             round((offset[1]-.017-row["stalls"]*.001) % .09, 6)]
    if not row["slip"]:
        return recipe(proposed | 2, shift, position, [x-position[0], -12*x/51-position[1]])
    return recipe(proposed, shift, position)


def exposed(row):
    m = row["mask"]
    if "challenge" in row and not row.get("exposure", {}).get("passed"):
        return False
    return (not m & 1 or row["grade"] > 0) and (not m & 2 or row["slip"] > 0) and (
            not m & 4 or row["lightLevels"] > 1)


def score(row):
    return (-row["rms"],) if "rms" in row else (row["places"], -row["stalls"])


def select(rows, trials, confirmation, fixed=False):
    """Treat the full lesson as incumbent, even if some factors were missed."""
    if fixed:
        return 0
    eligible = [i for i in range(1, len(rows)) if exposed(rows[i])
                and score(trials[i]) > score(trials[0])
                and score(confirmation[i]) > score(confirmation[0])]
    return max(eligible, key=lambda i: score(trials[i]), default=0)


def tissue(state):
    if state is None:
        return
    tick = state["tick"]
    if type(tick) is not int or tick < 180 or tick % 180 or not state["memory"]:
        raise ValueError("Expected complete Dreamscape room")
    return dict(tick=tick, memory=state["memory"])


def design(boards, prior, seed, parent, fixed, research=None):
    from .hive_school import call, plan, worker_command
    cmd = worker_command(boards, "dna")

    def practice(dna):
        return call(cmd, dict(boards=boards, seed=seed, dna=dna, priors=[prior]))

    genes = [recipe(7), recipe(0)]
    forks = [practice(d) for d in genes]
    rows = [r["row"] for r in forks]
    question = plan(rows[::-1])
    genes.append(generate(rows[0], question["next"], parent))
    if research:
        from .dream_genome import express
        genes.append(express(research, genes[2]))
    for dna in genes[2:]:
        forks.append(practice(dna))
        rows.append(forks[-1]["row"])
    for row in rows:
        row["exposed"] = exposed(row)

    def exam(indices, delta, offset):
        return call(cmd, dict(boards=boards, seed=seed+delta, dna=recipe(7, offset),
                              priors=[tissue(forks[i]["state"]) for i in indices], exam=True))

    trials = exam(range(len(genes)), 101, (.027, -.019))
    confirmation = exam(range(len(genes)), 157, (-.016, -.026))
    winner = select(rows, trials, confirmation, fixed)
    # Freeze before checking an unseen shift. No exam tissue is retained.
    dna = genes[winner]
    chosen = forks[winner]["state"]
    check = exam([0, winner], 307, (.038, .022))
    a, b = map(score, check)
    report = dict(seed=seed, start=digest(prior), question=question, genes=genes, training=rows,
                  trials=trials, confirmation=confirmation, winner=winner, dna=dna, heldout=check, end=digest(tissue(chosen)),
                  verdict="better" if b>a else "worse" if b<a else "tie")
    if research:
        report["research"] = research
    return chosen, report


def board_for(brain):
    from .dreamscape import roster
    if brain.startswith("lumen"):
        return {brain: roster(together=True)[brain]}
    return {brain: roster(include_aurora=brain == "aurora")[brain]}


def summary(report):
    name = ["full terrain", "nursery", "hive variation", "research variation"][report["winner"]]
    def show(row):
        if "rms" in row:
            return f"forecast RMS {row['rms']:.6g}"
        return f"{row['places']} cells and {row['stalls']} stalls"
    a, b = report["heldout"]
    return f"{name}, mask {report['dna']['mask']}. Fresh test {report['verdict']}. Standard {show(a)}. Selected {show(b)}."


def describe(brain, n, report, fixed):
    rows = report["training"]
    choice = report["winner"]
    def metric(row):
        return f"{row['rms']:.6f}" if "rms" in row else f"{row['places']} / {row['stalls']}"
    direction = ("Lower forecast RMS wins on identical sensory packets."
                 if "rms" in report["trials"][0] else
                 "More cells wins in free movement. Fewer powered stalls break ties.")
    reason = ("Selection disabled." if fixed else
              "An exposed alternative beat the full lesson on both screens." if choice else
              "No exposed alternative beat the full lesson twice. Kept the standard.")
    lines = [f"# Dream DNA for {brain}", "", f"Round {n}. " + summary(report), "", reason, "",
             direction, "", "Mask bits add 1 for relief, 2 for patchy grip and 4 for moving light.",
             "Exposure checks measured slope, slipping and light variation in the practice room.",
             "", "Lesson | Mask | Cells | Stalls | Slip steps | Exposed | Screen A | Screen B",
             "---|---:|---:|---:|---:|---|---:|---:"]
    labels = ["Full", "Nursery", "Hive variation"]
    if "research" in report:
        labels.append("Research variation")
    for i, label in enumerate(labels):
        row = rows[i]
        lines.append(f"{label} | {row['mask']} | {row['places']} | {row['stalls']} | {row['slip']} | "
                     f"{row['exposed']} | {metric(report['trials'][i])} | {metric(report['confirmation'][i])}")
    if "research" in report:
        research = report["research"]
        gene = research["gene"]
        lines += ["", f"Research question from {gene['source']} ({gene['cue']}). "
                  f"Timeline revision {research['timeline'][:12]}. "
                  "Only the proposed room came from this source."]
        if "exposure" in rows[-1]:
            e = rows[-1]["exposure"]
            lines += ["", f"Exposure for {gene['cue']} - {e['first']} {e['firstLabel']}, "
                      f"{e['second']} {e['secondLabel']}."]
    row = rows[choice]
    lines += ["", f"Kept {sum(row['changed'].values())} changed memory stores and "
              f"{row['replayed']} rehearsals in the selected lesson.",
              "", "Each screen and fresh test used a disposable copy. A tie with the standard "
              "when it was selected is a self-comparison. No improvement is established by that tie.", ""]
    return "\n".join(lines)


def run(args):
    from .dreamscape import put, plugged_in
    if args.hours is not None and (not math.isfinite(args.hours) or args.hours <= 0):
        raise ValueError("Expected finite positive hours")
    if (args.rounds is not None and args.rounds < 1) or not 0 <= args.seed < 2**31:
        raise ValueError("Expected positive rounds and a nonnegative 31-bit seed")
    boards = board_for(args.brain)
    key = dict(version=VERSION, brain=args.brain, board=digest(boards), seed=args.seed, fixed=args.fixed)
    home = args.folder
    home.mkdir(parents=True, exist_ok=True)
    latest = home/"latest.json"
    lock = home/"RUNNING"
    with lock.open("x") as f:
        f.write(str(os.getpid()))
    try:
        if latest.exists():
            data = json.loads(latest.read_bytes())
            if args.source or data.get("key") != key:
                raise ValueError("Use the original brain, board, seed and mode without --from")
            n = data["index"]
            prior = tissue(data["states"][args.brain])
            if digest(prior) != data["report"]["end"]:
                raise ValueError("Changed tissue")
            parent = data["report"]["dna"]
        else:
            if args.verify or any(p != lock for p in home.iterdir()):
                raise ValueError("Expected an empty new folder or a Dream DNA checkpoint")
            prior = None
            if args.source:
                source = json.loads(args.source.read_bytes())
                if "key" in source and source["key"]["board"] != key["board"]:
                    raise ValueError("Incompatible source board")
                if args.brain not in source.get("states", {}):
                    raise ValueError("Individual absent from source checkpoint")
                prior = tissue(source["states"][args.brain])
                if "key" in source and source["report"]["end"] != digest(prior):
                    raise ValueError("Source tissue changed")
                if not prior:
                    raise ValueError("Missing individual")
            n, parent = 0, None
        if args.verify:
            out, report = design(boards, data["before"], args.seed+n-1, data["parent"], args.fixed,
                                 data["report"].get("research"))
            if report != data["report"] or out != data["states"][args.brain]:
                raise ValueError("Cold replay diverged")
            print("Matched DNA, measurements and complete state", n)
            return 0
        end = time.monotonic() + 3600*args.hours if args.hours else None
        target = n + (args.rounds or 1)
        while time.monotonic() < end if end is not None else n < target:
            if (home/"STOP").exists() or not plugged_in():
                print("Paused at room boundary", n)
                break
            if end and os.name == "nt":
                import ctypes
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
            from .dream_genome import proposal
            if args.challenge:
                research = dict(timeline="manual", gene=dict(source="manual", cue=args.challenge, target=args.brain))
            else:
                research = None if args.no_research else proposal(args.brain, n)
            state, report = design(boards, prior, args.seed+n, parent, args.fixed, research)
            n += 1
            data = dict(key=key, index=n, before=prior, parent=parent,
                        states={args.brain: state}, report=report)
            put(home/f"dna-{n:05}.json", json.dumps(dict(key=key, **report), indent=2))
            put(latest, json.dumps(data, allow_nan=False))
            put(home/"Dreamscape.md", describe(args.brain, n, report, args.fixed))
            prior, parent = tissue(state), report["dna"]
            print(args.brain, n, summary(report), flush=True)
    finally:
        if args.hours and os.name == "nt":
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        lock.unlink()
    return 0
