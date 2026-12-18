"""Launch Pandora, the local Creepy Crawlers workbench."""
import argparse
import json
import re
import sqlite3
import subprocess
import sys

from . import __version__
from .catalog import ROOT, KINDS, brief, catalog, doctor, preview, search
from . import growth
from .registry import LAYERS, bind, handoff
from .routes import BODIES, ROUTES, accepts, module as route_module


def parser(commands=None):
    p = argparse.ArgumentParser(prog="python -m pandora", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="action")
    from . import seam_port
    seam_port.arguments(sub)
    study = sub.add_parser("cognition", help="Probe what Pandora's own recall operations preserve")
    study.add_argument("folder", help="fresh report directory, or prior report for verification")
    study.add_argument("--recovery", action="store_true", help="challenge cancellation and alternate routes")
    mode = study.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--try", dest="probe", nargs=2, metavar=("PORT", "MASK"))
    sub.add_parser("history", help="Prepare or check research intake")
    sub.add_parser("homeostasis", help="Review research handoffs or control the optional local task")
    sub.add_parser("librarian", help="Find comparisons, trace the body or check a change")
    sub.add_parser("growth", help="Inspect local practice or teach a reviewed correction")
    from agent_shelf.communication.runner import arguments as communication_arguments
    communication_arguments(sub.add_parser("communication", help="Run the local hive communication school or shadow cycle"))
    from insight import arguments as insight_arguments
    insight_arguments(sub.add_parser("insight", help="Audit experiment descriptions and recursive reuse locally"))
    eat = sub.add_parser("eat", help="Digest explicit category statements and test twin transfer")
    eat.add_argument("source", help="wordnet, shelf, or a local UTF-8 text file")
    eat.add_argument("--inspect", action="store_true", help="read partial meals without development")
    eat.add_argument("--out", help="fresh private JSON file including vocabulary and genome")
    lab = sub.add_parser("investigate", help="Replay the recursive Aurora and Genesis laboratory")
    lab.add_argument("folder", help="fresh local output directory or previously recorded run")
    lab.add_argument("--verify", action="store_true", help="check the archive and needs memory")
    lab.add_argument("--draw", action="store_true", help="draw a measured Escher plate on first run")
    ship = sub.add_parser("ship", help="Deliver experiment genomes to Argiope locally")
    ship.add_argument("mode", choices=["new", "capture", "build", "check", "inventory"], default="build", nargs="?")
    ship.add_argument("source", nargs="?")
    ship.add_argument("--title")
    from .dream_dna import arguments
    arguments(sub.add_parser("dream", help="Design offline Dreamscape lessons for one rolling brain"))
    cajal = sub.add_parser("cajal", help="trace one ear impulse to the voice taps offline")
    cajal.add_argument("founder", choices=["spark", "yang"])
    cajal.add_argument("channel", type=int, choices=range(8))
    clock = sub.add_parser("einstein", help="predict selector use from ordered events offline")
    clock.add_argument("events", nargs="*", help="0 1 read route wait, in time order")
    clock.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    linguist = sub.add_parser("chomsky", help="parse hive conditions or analyze an SLR grammar offline")
    linguist.add_argument("source", nargs="?", help="expression, or space-separated terminals for a custom grammar")
    linguist.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    linguist.add_argument("--grammar", help="JSON list of [head, ...body] rules")
    linguist.add_argument("--analyze", action="store_true", help="inspect grammar without a pupil")
    linguist.add_argument("--formal", action="store_true", help="run the deterministic reference only")
    linguist.add_argument("--trace", action="store_true", help="show parser decisions")
    linguist.add_argument("--env", help="JSON object of Boolean or integer input values")
    linguist.add_argument("--compare", help="test equivalence over up to twelve Boolean inputs")
    spare = sub.add_parser("mendel-spare", help="try a reversible change on a simulated spare fork")
    spare.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    spare.add_argument("--switches", default="000")
    spare.add_argument("--target", choices=("A", "B", "C"), default="A")
    spare.add_argument("--stage", dest="practice", choices=("practice", "slow"), help="load a later checkpoint")
    spare.add_argument("--control", choices=("skip", "opposite", "block", "must"))
    pupil = sub.add_parser("mendel-bench", help="ask a grown Mendel to toggle one simulated fork branch")
    pupil.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    pupil.add_argument("--switches", default="010")
    pupil.add_argument("--target", choices=("A", "B", "C"), default="A")
    pupil.add_argument("--alone", action="store_true")
    stopping = sub.add_parser("cajal-stop", help="diagnose simultaneous branch failures at a price")
    stopping.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    stopping.add_argument("--network", type=int, default=73)
    stopping.add_argument("--price", type=float, choices=(0, .12, .40), default=.12,
                          help="select the pupil trained at this price")
    stopping.add_argument("--uneven", type=int, choices=(1, 2), default=0,
                          help="move paths from A to C")
    stopping.add_argument("--force-count", type=int, choices=range(5), help="control only")
    investigate = sub.add_parser("cajal-investigate", help="move a break and watch two live probes")
    investigate.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    investigate.add_argument("--network", type=int, default=73)
    investigate.add_argument("--blind-choice", action="store_true")
    swaps = sub.add_parser("cajal-switch", help="watch Cajal adapt to hidden cable swaps")
    swaps.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    swaps.add_argument("--freeze-probe", action="store_true")
    swaps.add_argument("--fixed", action="store_true")
    bench = sub.add_parser("cajal-bench", help="ask a schooled Cajal to probe two matched specimens")
    bench.add_argument("--seed", type=int, choices=(11, 29, 47), default=11)
    bench.add_argument("--sockets", type=int, nargs=2, choices=range(8), default=[0, 2])
    bench.add_argument("--cut", choices=("deaf", "split", "motor", "unplug", "drive"))
    bench.add_argument("--newborn", action="store_true")
    from . import anatomy
    anatomy.arguments(sub)
    from .needs import arguments
    arguments(sub)
    grow = sub.add_parser("grow", help="run a creature goal through the local hive, genome and field board")
    grow.add_argument("request")
    grow.add_argument("--out", required=True, help="new directory for the audit")
    grow.add_argument("--body", choices=["T1","free-kraken","kraken-glands",*BODIES], help="scope a want to a body (Lab: hive or designer experiments)")
    grow.add_argument("--test", choices=["travel-memory","strain",*ROUTES], help="bind a previously agreed test")
    grow.add_argument("--from-need", type=int, help="link an unresolved need to the T1 investigation")
    grow.add_argument("--intake-only", action="store_true", help="stop after the T1 wants sheet and plan")
    grow.add_argument("--reference", action="store_true", help="explicitly run an earlier comparison route")
    verify = sub.add_parser("verify", help="replay a creature audit without new model calls")
    verify.add_argument("folder")
    verify.add_argument("--goal", help="require an exact match to the original owner goal")
    hive = sub.add_parser("hive", help="plan and review a catalog operation with local Qwen3-1.7B")
    hive.add_argument("operation")
    hive.add_argument("request")
    hive.add_argument("--out", required=True, help="new directory for the local record")
    hive.add_argument("--experiment", action="store_true", help="run a registered neural experiment")
    web = sub.add_parser("ui", help="open local chat (default)")
    web.add_argument("--port", type=int, default=0, help="default: choose an unused port")
    web.add_argument("--no-browser", action="store_true")
    web.add_argument("--t1-control",action="store_true",help="Allow T1 control for everyone on this viewer")
    web.add_argument("--lan", metavar="IP/PREFIX", help="HTTPS viewer open to everyone on the specified private subnet")
    web.add_argument("--bolt-trace", help="Open Frankenbolt and follow one local deploy JSONL file")
    from . import speech
    speech.arguments(sub)
    conversation = sub.add_parser("conversation", help="Local text and voice page")
    conversation.add_argument("--port", type=int, default=0)
    conversation.add_argument("--no-browser", action="store_true")
    ear = sub.add_parser("ear", help="Teach local microphone phrases without desktop dictation")
    ear.add_argument("--quiet", action="store_true", help="No spoken replies")
    terminal = sub.add_parser("chat", help="use chat in the terminal")
    terminal.add_argument("--save-routes", metavar="NEW_FILE",
                          help="save loaded routes and new /teach corrections on quit or EOF")
    for session in (terminal, web):
        session.add_argument("--steampunk", action="store_true",
                             help="prepare a search index for repeated queries")
    ask = sub.add_parser("ask", help="ask a question in ordinary English")
    ask.add_argument("question", nargs="+")
    ask.add_argument("--json", action="store_true")
    learn = sub.add_parser("learn", help="replay reviewed phrases and save fallback routes")
    learn.add_argument("examples", help="JSON list of phrase and operation pairs")
    learn.add_argument("--out", required=True, help="new local JSON file")
    for session in (ask, terminal, web):
        session.add_argument("--routes", help="load local fallback routes created by learn")
        session.add_argument("--suggest", action="store_true",
                             help="suggest a tool from combinations of reviewed phrases")
    audit = sub.add_parser("coverage", help="count mapped levels, adapters and gaps")
    audit.add_argument("--json", action="store_true")
    audit.add_argument("--all", action="store_true", help="emit every operation and alias as JSON")
    port = sub.add_parser("port", help="bind a request to one level without executing it")
    port.add_argument("operation")
    port.add_argument("level", choices=LAYERS)
    port.add_argument("request", nargs="*", default=[])
    port.add_argument("--text", action="store_true", help="render the packet for a reader")
    layers = sub.add_parser("levels", aliases=["mirror"], help="trace an operation or expand its Mirror checks")
    layers.add_argument("operation", nargs="?")
    layers.add_argument("bits", nargs="?")
    layers.add_argument("--json", action="store_true")
    freud = sub.add_parser("freud", help="watch the internal states of a binary check")
    freud.add_argument("operation", choices=["check"])
    freud.add_argument("bits", help="claim, trace, noise")
    freud.add_argument("--json", action="store_true")
    ego = sub.add_parser("ego", help="price a Mirror check, e.g. ego check 011 3")
    ego.add_argument("operation")
    ego.add_argument("site", help="three bits for check, or a Mirror level or port")
    ego.add_argument("price", nargs="?", default=2)
    ego.add_argument("risk", nargs="?")
    ego.add_argument("--json", action="store_true")
    it = sub.add_parser("it", help="inspect this runtime and its compute capabilities")
    it.add_argument("--probe", action="store_true", help="test small calculations in child processes")
    it.add_argument("--json", action="store_true")
    maintenance = sub.add_parser("maintenance", help="compress large clean result files in this checkout on NTFS")
    maintenance.add_argument("--dry-run", action="store_true", help="inventory candidates without compressing")
    check = sub.add_parser("doctor", help="check this checkout and optional dependencies")
    check.add_argument("--release", action="store_true", help="check catalog against local Git HEAD")
    ls = sub.add_parser("list", help="search paths, modules and workflows")
    ls.add_argument("terms", nargs="*")
    ls.add_argument("--kind", choices=sorted(set(KINDS.values()) | {"module", "workflow", "tool", "checkpoint", "circuit"}))
    ls.add_argument("--json", action="store_true")
    show = sub.add_parser("show", help="preview a file and its command")
    show.add_argument("name")
    run = sub.add_parser("run", help="run a trusted script, module or board from the root")
    run.add_argument("name")
    run.add_argument("args", nargs=argparse.REMAINDER)
    flow = sub.add_parser("brief", help="print a workflow request or send it to an explicit agent command")
    flow.add_argument("workflow")
    flow.add_argument("request")
    flow.add_argument("--agent", nargs=argparse.REMAINDER, metavar="COMMAND",
                      help="execute COMMAND with the brief on stdin, e.g. --agent codex exec -")
    if commands is not None:
        commands.update(sub.choices)
    return p


def chat(entries, save_routes=None):
    from pathlib import Path
    from .catalog import NO_MATCH, SUGGESTION
    from .learn import replay, save
    if save_routes and Path(save_routes).exists():
        raise ValueError("Choose a new file for --save-routes.")
    previous = []
    missed = None
    changed = False
    print("Pandora · offline search. Type help or quit.")
    while True:
        try:
            parts = []
            line = input("> ").strip()
            if line.lower() in ("exit", "quit"):
                break
            parts = line.split(maxsplit=1)
            if parts and parts[0] == "/teach":
                if not missed or len(parts) != 2:
                    raise ValueError("After a missed question, type /teach OPERATION.")
                update = replay(entries, [[missed, parts[1]]])
                growth.note("review", growth.address(missed), "session")
                entries.routes = {**getattr(entries, "routes", {}), **update}
                changed = True
                line = missed
                print(f"Learned {line!r} for this session.")
            missed = None
            answer, previous = growth.interact(entries, line or "help", previous)
            print(answer)
            from .needs import observe_search
            observe_search(line,answer)
            if answer == NO_MATCH or answer.startswith(SUGGESTION):
                missed = line
                print("Type /teach OPERATION to correct this question.")
            for i, name in enumerate(previous, 1):
                print(i, name)
        except EOFError:
            break
        except (ValueError, OSError) as exc:
            if parts and parts[0] == "/teach":
                growth.note("review", "session", "rejected")
            print(exc)
    if changed and save_routes:
        save(entries.routes, save_routes)
        print(f"Saved routes to {save_routes}")


def main():
    if sys.argv[1:2] == ["history"]:
        from . import intake
        return intake.main(sys.argv[2:])
    if sys.argv[1:2] == ["homeostasis"]:
        from librarian.homeostasis import control
        return control(sys.argv[2:])
    if sys.argv[1:2] == ["librarian"]:
        from librarian.relations import main as librarian
        return librarian(sys.argv[2:])
    if sys.argv[1:2] == ["growth"]:
        return growth.run("growth", lambda: growth.main(sys.argv[2:]))
    try:
        p = parser()
    except ModuleNotFoundError:
        growth.note("command", "startup", "error")
        print("Missing module. Check git sparse-checkout list. "
              "You can still run python -m pandora growth.", file=sys.stderr)
        raise
    args = sys.argv[1:] or ["ui"]
    if not args[0].startswith("-") and (len(args[0].split()) > 1 or
            args[0].lower() in {"how", "what", "which", "who", "where", "why", "could", "please",
                                "explain", "find", "can", "draft", "trace", "replay", "describe"}):
        args = ["ask", *args]
    try:
        opts = p.parse_args(args)
    except SystemExit as exc:
        growth.note("command", "parser", "error" if exc.code else "completed")
        raise
    if opts.action == "cognition":
        if opts.recovery:
            from .recovery_lab import run, try_case
        else:
            from .self_study import run, try_case
        if opts.probe:
            try_case(opts.folder, opts.probe[0], int(opts.probe[1]))
        else:
            run(opts.folder, opts.verify)
        return
    return growth.run(opts.action, lambda: dispatch(p, opts))


def dispatch(p, opts):
    if opts.action == "seam":
        from . import seam_port
        return seam_port.run(opts)
    if opts.action == "insight":
        from insight import command
        return command(opts)
    if opts.action == "eat":
        from .eat import meal
        try:
            meal(opts.source, opts.out, opts.inspect)
        except (OSError, ValueError) as exc:
            p.error(str(exc))
        return
    if opts.action == "investigate":
        from .recursive_lab import report
        if opts.draw and opts.verify:
            p.error("Drawing needs a fresh output directory")
        evidence = report(opts.folder, opts.verify)
        if opts.draw:
            from .lesson_plate import render
            render(opts.folder, evidence)
        return
    if opts.action == "dream":
        from .dream_dna import run
        return run(opts)
    if opts.action == "maintenance":
        from .maintenance import maintain
        try:
            report = maintain(dry_run=opts.dry_run)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(json.dumps(report, indent=2))
        return int(bool(report["errors"]) or (not opts.dry_run and report["backend"] == "unavailable"))
    if opts.action == "ship":
        from .ship import command
        try:
            return command(opts)
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            p.error(str(exc))
    if opts.action == "einstein":
        from .einstein_time import predict
        try:
            print(json.dumps(predict(opts.events, opts.seed), indent=2))
        except (ValueError, OSError) as exc:
            p.error(str(exc))
        return
    if opts.action == "chomsky":
        from .chomsky_school import bench
        try:
            print(json.dumps(bench(opts), indent=2))
        except (ValueError, OSError) as exc:
            p.error(str(exc))
        return
    if opts.action == "mendel-spare":
        from .mendel_spare import bench
        print(bench(opts.seed, opts.switches, opts.target, opts.control, opts.practice))
        return
    if opts.action == "mendel-bench":
        from .mendel_school import bench
        print(bench(opts.seed, opts.switches, opts.target, opts.alone))
        return
    if opts.action == "cajal-stop":
        from .cajal_stop import bench
        print(bench(opts.seed, opts.network, opts.price, opts.force_count, opts.uneven))
        return
    if opts.action == "cajal-investigate":
        from .cajal_inquiry import investigate
        print(investigate(opts.seed, opts.network, opts.blind_choice))
        return
    if opts.action == "cajal-switch":
        from .cajal_reversal import demonstrate
        print(demonstrate(opts.seed, opts.freeze_probe, opts.fixed))
        return
    if opts.action == "cajal-bench":
        from .cajal_school import bench
        print(json.dumps(bench(opts.seed, opts.sockets, opts.cut, opts.newborn), indent=2))
        return
    if opts.action == "cajal":
        from cajal import probe
        print(json.dumps(probe(opts.founder, opts.channel), indent=2))
        return
    if opts.action == "communication":
        from agent_shelf.communication.runner import main as communication_main
        return communication_main(opts)
    if opts.action == "grow" and opts.body in ("free-kraken", "kraken-glands"):
        if opts.reference or opts.test or opts.from_need is not None or opts.intake_only:
            p.error("The free swimmer accepts a goal and output directory")
        from . import kraken_forecast
        print(json.dumps(kraken_forecast.grow(opts.request, opts.out, glands=opts.body=="kraken-glands"), indent=2))
        return 0
    if opts.action == "grow" and not opts.reference and not opts.body and not opts.test and re.search(r"\b(kraken|octopus|octopi|cephalopods?)\b", opts.request, re.I):
        from . import kraken
        print(json.dumps(kraken.grow(opts.request, opts.out), indent=2))
        return 0
    bolt_tests = tuple(ROUTES)
    if opts.action == "grow" and (opts.body in BODIES or opts.test in bolt_tests):
        if (not accepts(opts.test, opts.body) or (opts.reference and opts.test != "lobes")
                or opts.from_need is not None or opts.intake_only):
            p.error("Choose " + "; ".join(f"--body {kind} with --test " + ", ".join(k for k, v in ROUTES.items() if v == kind)
                                          for kind in BODIES))
        from importlib import import_module
        route = import_module("."+route_module(opts.test, opts.reference), __package__)
        print(json.dumps(route.grow(opts.request, opts.out), indent=2))
        return 0
    if opts.action == "grow" and opts.test == "strain":
        if opts.reference or opts.intake_only or opts.from_need is not None:
            p.error("The isolated material test requires its own fresh run.")
        from . import strain
        print(json.dumps(strain.grow(opts.request, opts.out), indent=2))
        return 0
    if opts.action == "grow" and (opts.body or opts.test or opts.from_need is not None or opts.intake_only or
                                  re.search(r"\bT1\b", opts.request, re.I) or
                                  (re.search(r"\bexploration\b", opts.request, re.I)
                                   and re.search(r"\bfirst want\b", opts.request, re.I))):
        if opts.reference and (opts.body or opts.test or opts.from_need is not None or opts.intake_only):
            p.error("The reference route does not accept pipeline options.")
        if not opts.reference:
            from . import pipeline
            result = pipeline.grow(opts.request, opts.out, parent=opts.from_need, intake_only=opts.intake_only,
                                   agreed_test=opts.test)
            print(json.dumps(result, indent=2))
            return 0
    if opts.action == "grow" and re.search(r"\bexploration\b", opts.request, re.I) and re.search(r"\bfirst want\b", opts.request, re.I):
        from . import first_want
        print(json.dumps(first_want.grow(opts.request, opts.out), indent=2))
        return 0
    if opts.action == "grow" and re.search(r"\bT1\b", opts.request, re.I) and re.search(r"\b(light|illumination|brightness)\b", opts.request, re.I):
        from . import light_lab, light_view
        receipt = light_lab.grow(opts.request, opts.out)
        light_view.publish(opts.out, receipt)
        print(json.dumps(receipt, indent=2))
        return 0
    if opts.action == "verify":
        from pathlib import Path
        recorded = json.loads((Path(opts.folder)/"request.json").read_bytes())
        if recorded.get("operation") in [f"pandora/{name}.py" for name in bolt_tests]:
            from importlib import import_module
            route = import_module("."+recorded["operation"][8:-3], __package__)
            if opts.goal is not None and recorded["request"] != opts.goal:
                p.error("Different goal")
            print(json.dumps(route.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/kraken_forecast.py":
            from . import kraken_forecast
            if opts.goal is not None and recorded["request"] != opts.goal:
                p.error("Different goal")
            print(json.dumps(kraken_forecast.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/kraken.py":
            from . import kraken
            if opts.goal is not None and recorded["request"] != opts.goal:
                p.error("Different goal")
            print(json.dumps(kraken.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/strain.py":
            from . import strain
            if opts.goal is not None and recorded["request"] != opts.goal:
                p.error("Different goal")
            print(json.dumps(strain.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/pipeline.py":
            from . import pipeline
            if opts.goal is not None and recorded.get("request") != opts.goal:
                p.error("This receipt belongs to a different goal.")
            print(json.dumps(pipeline.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/first_want.py":
            from . import first_want
            if opts.goal is not None and recorded.get("request") != opts.goal:
                p.error("This receipt belongs to a different goal.")
            print(json.dumps(first_want.verify(opts.folder), indent=2))
            return 0
        if recorded.get("operation") == "pandora/light_lab.py":
            from . import light_lab
            if opts.goal is not None and recorded.get("request") != opts.goal:
                p.error("This receipt belongs to a different goal.")
            print(json.dumps(light_lab.verify(opts.folder), indent=2))
            return 0
    if opts.action == "grow" and re.search(r"\bT1\b", opts.request, re.I):
        from . import t1, t1_review
        from pathlib import Path
        result = t1.grow(opts.request, opts.out)
        receipt = json.loads((Path(opts.out)/"verified.json").read_bytes())
        t1_review.inspect(opts.out, result, receipt["digest"])
        return 0
    if opts.action == "it":
        from .it import report, describe
        data = report(opts.probe)
        print(json.dumps(data, indent=2) if opts.json else describe(data))
        return 0
    entries = catalog()
    from . import anatomy
    if opts.action in anatomy.VIEWS:
        return anatomy.command(entries,opts)
    entries.suggest = getattr(opts, "suggest", False)
    if opts.action == "learn":
        from .learn import learn
        routes = learn(entries, opts.examples, opts.out)
        for phrase, target in routes.items():
            print(f"{phrase} -> levels {target}")
        return 0
    if getattr(opts, "routes", None):
        from .learn import load
        entries.routes = load(entries, opts.routes)
    if opts.action == "needs":
        from .needs import command
        return command(entries,opts)
    if opts.action in ("grow","hive"):
        from .needs import run_observed
        run_observed(entries,opts)
        return 0
    if opts.action == "verify":
        from .hive import verify
        if opts.goal is not None:
            from pathlib import Path
            recorded = json.loads((Path(opts.folder)/"request.json").read_bytes())
            if recorded.get("request") != opts.goal:
                p.error("This receipt belongs to a different goal.")
        print(json.dumps(verify(opts.folder), indent=2))
        return 0
    if getattr(opts, "steampunk", False):
        from .steampunk import SearchIndex
        entries.search_index = SearchIndex(entries)
    if opts.action == "ask":
        answer, choices = growth.interact(entries, " ".join(opts.question))
        from .needs import observe_search
        observe_search(" ".join(opts.question),answer)
        if opts.json:
            print(json.dumps(dict(answer=answer, choices=choices), indent=2))
        else:
            print(answer)
            for i, choice in enumerate(choices, 1):
                print(i, choice)
        return 0
    if opts.action == "coverage":
        from .language import coverage_text
        report = entries.registry.coverage(opts.all)
        print(json.dumps(report, indent=2) if opts.json or opts.all else coverage_text(report))
        return 0
    if opts.action == "port":
        packet = bind(entries, opts.operation, opts.level, " ".join(opts.request))
        print(handoff(packet) if opts.text else json.dumps(packet, indent=2))
        return 0
    if opts.action == "freud":
        from .freud import describe, inspect_check
        data = inspect_check(entries, opts.bits)
        print(json.dumps(data, indent=2) if opts.json else describe(data))
        return 0
    if opts.action == "ego":
        from .ego import plan, describe
        result = plan(entries, opts.operation, opts.site, opts.price, opts.risk)
        print(json.dumps(result, indent=2) if opts.json else describe(result))
        return 0
    if opts.action in ("levels", "mirror"):
        from .levels import describe, levels
        data = levels(entries, opts.operation, opts.bits)
        print(json.dumps(data, indent=2) if opts.json else describe(data, opts.action == "mirror"))
        return 0
    if opts.action == "ui":
        from .server import serve
        return serve(entries, opts.port, opts.no_browser, opts.bolt_trace, opts.lan, getattr(opts,'t1_control',False))
    if opts.action == "conversation":
        from .conversation import serve
        return serve(entries, opts)
    if opts.action == "ear":
        from . import local_ear
        return local_ear.run(entries, opts)
    if opts.action == "speech":
        from . import speech
        return speech.run(entries, opts)
    if opts.action == "chat":
        return chat(entries, opts.save_routes)
    if opts.action == "doctor":
        report = doctor(entries, opts.release)
        print(json.dumps(report, indent=2))
        if opts.release and any(report[k] for k in ("missing_workflows", "only_local", "changed_or_deleted")):
            return 1
        return 0 if "AGENTS.md" in entries and "log/show.py" in entries else 1
    if opts.action == "list":
        results = search(entries, " ".join(opts.terms), opts.kind)
        if not results and opts.terms:
            from .needs import observe_search, NO_MATCH
            observe_search(" ".join(filter(None,[opts.kind,*opts.terms])),NO_MATCH)
        if opts.json:
            print(json.dumps([e.info() for e in results], indent=2))
        else:
            for e in results:
                print(f"{e.kind:9} {e.name}  {e.description}".rstrip())
        return 0
    if opts.action == "brief":
        message = brief(entries, opts.workflow, opts.request)
        if opts.agent is None:
            print(message)
            return 0
        if not opts.agent:
            p.error("--agent requires an explicit command")
        return subprocess.run(opts.agent, cwd=ROOT, input=(message + "\n").encode()).returncode
    entry = entries.get(opts.name) or entries.get(opts.name.upper())
    if not entry:
        p.error("Unknown entry. Try list followed by a topic.")
    if opts.action == "show":
        print(json.dumps(entry.info(), indent=2))
        print(preview(entry))
        return 0
    from .creature import PROJECTS, REFERENCES
    if entry.path in PROJECTS:
        p.error('Use python -m pandora grow "goal" --out NEW_FOLDER for this body.')
    if entry.path in REFERENCES:
        print("Reference only. This run cannot verify the creature workflow.", file=sys.stderr)
    cmd = entry.command()
    if not cmd:
        p.error("Use show to inspect this entry or brief for a workflow.")
    if entry.kind == "board" and "agent_shelf/compose.py" not in entries:
        p.error("Board composer missing from this checkout.")
    return subprocess.run([*cmd, *opts.args], cwd=ROOT).returncode


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (ValueError, TypeError, OSError, RuntimeError, sqlite3.Error, subprocess.SubprocessError) as error:
        sys.exit(f"Pandora: {error}")

