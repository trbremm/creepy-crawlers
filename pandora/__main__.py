"""Launch Pandora, the local Creepy Crawlers workbench."""
import argparse
import json
import subprocess
import sys

from . import __version__
from .catalog import ROOT, KINDS, brief, catalog, doctor, preview, reply, search
from .registry import LAYERS, bind, handoff


def parser(commands=None):
    p = argparse.ArgumentParser(prog="python -m pandora", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="action")
    web = sub.add_parser("ui", help="open local chat (default)")
    web.add_argument("--port", type=int, default=0, help="default: choose an unused port")
    web.add_argument("--no-browser", action="store_true")
    web.add_argument("--bolt-trace", help="Open Frankenbolt and follow one local deploy JSONL file")
    terminal = sub.add_parser("chat", help="use chat in the terminal")
    for session in (terminal, web):
        session.add_argument("--steampunk", action="store_true",
                             help="prepare a search index for repeated queries")
    ask = sub.add_parser("ask", help="ask a question in ordinary English")
    ask.add_argument("question", nargs="+")
    ask.add_argument("--json", action="store_true")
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


def chat(entries):
    previous = []
    print("Pandora · offline search. Type help or quit.")
    while True:
        try:
            line = input("> ").strip()
            if line.lower() in ("exit", "quit"):
                return
            answer, previous = reply(entries, line or "help", previous)
            print(answer)
            for i, name in enumerate(previous, 1):
                print(i, name)
        except EOFError:
            return
        except (ValueError, OSError) as exc:
            print(exc)


def main():
    p = parser()
    args = sys.argv[1:] or ["ui"]
    if not args[0].startswith("-") and (len(args[0].split()) > 1 or
            args[0].lower() in {"how", "what", "which", "who", "where", "why", "could", "please",
                                "explain", "find", "can", "draft", "trace", "replay", "describe"}):
        args = ["ask", *args]
    opts = p.parse_args(args)
    entries = catalog()
    if getattr(opts, "steampunk", False):
        from .steampunk import SearchIndex
        entries.search_index = SearchIndex(entries)
    if opts.action == "ask":
        answer, choices = reply(entries, " ".join(opts.question))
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
        return serve(entries, opts.port, opts.no_browser, opts.bolt_trace)
    if opts.action == "chat":
        return chat(entries)
    if opts.action == "doctor":
        report = doctor(entries, opts.release)
        print(json.dumps(report, indent=2))
        if opts.release and any(report[k] for k in ("missing_workflows", "only_local", "changed_or_deleted")):
            return 1
        return 0 if "AGENTS.md" in entries and "log/show.py" in entries else 1
    if opts.action == "list":
        results = search(entries, " ".join(opts.terms), opts.kind)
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
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Pandora: {error}")
