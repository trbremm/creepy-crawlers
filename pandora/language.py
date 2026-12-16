"""Offline English routing. Free text can inspect or draft, never launch a process."""
import json
import re

from .catalog import brief
from .registry import LAYERS, bind, registry

SYNONYMS = {
    "yourself": "pandora", "you": "pandora", "pandora itself": "pandora",
    "pandora's own routing": "pandora.ask", "routing": "pandora.ask",
    "the reviewer": "check", "review": "check", "reviewer": "check",
    "source check": "check", "claim check": "check", "review a claim": "check",
    "the research log": "log", "research log": "log", "lab queue": "queue",
    "volume compiler": "volumes", "research manager": "RESEARCH",
    "sandbox manager": "SANDBOX", "specialist coordinator": "specialist_coordinator",
    "treasurer": "treasury", "mirror": "pandora.mirror", "setup": "pandora.doctor",
}
DRAFTS = {
    "project": "PROJECT",
    "news": "NEWS", "briefing": "NEWS", "research": "RESEARCH", "investigation": "SPAWN",
    "next step": "NEXT", "sandbox": "SANDBOX", "promotion": "PROMOTE",
    "continuous investigation": "ADINFINITUM", "spawn": "SPAWN", "next": "NEXT",
    "promote": "PROMOTE", "ad infinitum": "ADINFINITUM", "adinfinitum": "ADINFINITUM",
}


def coverage_text(report):
    rows = [f"{report['entries']} catalog entries | {report['operations']} operations | "
            f"{report['aliases']} aliases", "Mapped means a source exists. Adapters prepare a route."]
    for name, counts in report["layers"].items():
        rows.append(name + " | " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())))
    rows.append("Awaiting a supplier: " + (", ".join(report["unresolved"]) or "none"))
    return "\n".join(rows)


def trace(entries, name=None, bits=None, expand=False):
    from .levels import levels, describe
    data = levels(entries, name, bits)
    links = [data.get("part"), data.get("role"), data.get("replay"), data.get("source")]
    links.extend(use["board"] for use in data.get("uses", []))
    links.extend([data.get("volume"), *data.get("steps", [])])
    return describe(data, expand), list(dict.fromkeys(k for k in links if isinstance(k, str) and k in entries))[:8]


def target(entries, phrase):
    index = registry(entries)
    phrase = phrase.strip().rstrip("?.!").strip(" '\"")
    phrase = re.sub(r"^(?:the |project )", "", phrase, flags=re.I)
    key = SYNONYMS.get(phrase.lower(), phrase)
    if key.casefold() in index.folded:
        return index.resolve(key)
    dotted = key.lower().replace(" ", ".")
    if key.lower().replace(" ", "_") in index.folded:
        return index.resolve(key.lower().replace(" ", "_"))
    if dotted in index.folded:
        return index.resolve(dotted)
    if "pandora." + dotted in index.folded:
        return index.resolve("pandora." + dotted)
    return None


def route(entries, text):
    """Return a reply or leave the request to ordinary catalog search."""
    line = re.sub(r"^(?:(?:can|could|would) you |please |i(?:'d| would) like to )+",
                  "", text.strip(), flags=re.I)
    q = line.lower().rstrip("?.!")
    if re.match(r"^(?:use pandora to |pandora )?(?:grow|build|create|make|improve|teach)\b", q):
        from .creature import target as creature_target
        try:
            body = creature_target(q)
        except ValueError:
            body = None
        if body and body in entries:
            return ("Use python -m pandora grow with the original goal in quotes and --out NEW_FOLDER. "
                    "This checks the local hive, genome and volumetric relay in a supported toddler. "
                    "Walking needs a separate test. Chat has not launched it.", [body])
    if q in ("hive", "local hive", "pandora hive", "how does the local hive work"):
        from .hive import PROJECTS
        available = [op for op in PROJECTS if op in entries]
        return ("Use python -m pandora hive OPERATION \"goal\" --out NEW_FOLDER "
                "for local Qwen planning and review. Add --experiment for a live adapter. "
                "Live adapters available here: " + (", ".join(available) or "none")), available
    if q in ("project it", "system capabilities", "what can this machine run",
             "what can this system run", "what can pandora run here"):
        from .it import describe, report
        return describe(report()), []
    if q == "freud" or q.startswith("freud "):
        from .freud import describe, inspect_check
        match = re.fullmatch(r"freud (?:check )?([01]{3})", q)
        if not match:
            return "Try freud check 010 (claim, trace, noise).", []
        return describe(inspect_check(entries, match[1])), []
    if q == "ego" or q.startswith("ego "):
        from .ego import plan, describe
        args = q.split()[1:]
        if not 2 <= len(args) <= 4:
            return "Try ego check 011 3 or ego notice board 4 0.5.", []
        return describe(plan(entries, *args)), []
    if q in ("levels", "mirror", "what levels are there", "show all levels"):
        return trace(entries)
    if q.startswith(("levels ", "mirror ")):
        verb, rest = line.split(maxsplit=1)
        pair = re.fullmatch(r"(.+?)\s+(\d+)", rest)
        name, bits = pair.groups() if pair else (rest, None)
        index = registry(entries)
        key = name if name.casefold() in index.folded else target(entries, name)
        return trace(entries, key or name, bits, verb.lower() == "mirror")
    if q.startswith("port "):
        pieces = line.split(maxsplit=3)
        if len(pieces) < 3:
            raise ValueError("Try port pandora agentic Explain the route")
        packet = bind(entries, pieces[1], pieces[2].lower(), pieces[3] if len(pieces) == 4 else "")
        return json.dumps(packet, ensure_ascii=False, indent=2), []
    layer = re.fullmatch(r"(?:show |give me |prepare |draft )?(?:me )?(?:the |an? )?("
                         + "|".join(LAYERS) + r") (?:level|port|adapter|version|handoff|brief) "
                         r"(?:of|for) ([^:]+)(?::\s*(.*))?", line, re.I)
    if layer:
        key = target(entries, layer[2])
        if key:
            return json.dumps(bind(entries, key, layer[1].lower(), layer[3] or text),
                              ensure_ascii=False, indent=2), []
    specific = re.fullmatch(r"(?:what(?:'s| is) (?:still )?missing|(?:show|list)(?: me)? (?:the )?(?:gaps|placeholders)) (?:for|in) (.+)", q)
    if specific:
        name = target(entries, specific[1])
        if name:
            data = registry(entries).record(name)
            gaps = [k for k, v in data["ports"].items() if v["status"] == "placeholder"]
            return (name + " | placeholders: " + (", ".join(gaps) or "none")
                    + "\nUse levels " + name + " to distinguish adapters from mapped sources.", [])
    if q in ("coverage", "gaps", "what is missing", "what's missing", "show coverage") or (
            re.search(r"\b(coverage|placeholders?|unimplemented|missing|gaps?)\b", q)
            and re.search(r"\b(pandora|levels|catalog|ports|still|which|what|show|list)\b", q)
            and " for " not in q):
        return coverage_text(registry(entries).coverage()), []
    draft = re.fullmatch(r"(?:draft|write|prepare|create|make|give me) (?:me )?(?:a |an )?("
                         + "|".join(DRAFTS) + r")(?: (?:brief|request|prompt))?"
                         r"(?:\s*(?::|about |for |on |to )\s*(.+))?", line, re.I)
    if draft:
        flow = DRAFTS[draft[1].lower()]
        if not draft[2]:
            return f"What should the {flow} brief cover? Type {flow}: followed by your request.", []
        return brief(entries, flow, draft[2]), []
    if re.fullmatch(r"(?:how (?:do|can) i )?(?:check|diagnose|inspect|verify|test) (?:my |the )?(?:setup|installation|dependencies|environment)", q) or q in (
            "am i ready to run pandora", "is my setup ready", "what dependencies do i need"):
        from .catalog import reply
        return reply(entries, "doctor")
    if re.fullmatch(r"(?:what(?:'s| is) new|what changed|(?:show|how do i see) (?:me )?(?:the )?(?:latest|recent) (?:notes|research|changes|discoveries))(?: lately| recently| today)?", q):
        from .catalog import reply
        return reply(entries, "recent")
    case = re.search(r"\b([01]{3})\b", q)
    if case and re.search(r"\b(check|review|reviewer|compare|replay|claim)\b", q):
        return trace(entries, "check", case[1], "mirror" in q)
    named = re.search(r"claim\s*(?:is|=|:)?\s*([01]).*?(?:trace|observed|observation)\s*(?:is|=|:)?\s*([01]).*?(?:noise|distraction)\s*(?:is|=|:)?\s*([01])", q)
    if named:
        return trace(entries, "check", "".join(named.groups()), "mirror" in q)
    queries = (
        r"(?:explain |show me |tell me )?how (.+?) works",
        r"how (?:does|do|would) (.+?) (?:work|fit together|operate|route requests)",
        r"(?:show|explain|trace|map|describe|inspect|compare|tell me about|what is|what's|how do i (?:run|use)|run|launch|open)(?: me)? (?:the )?(?:levels? (?:of|for) |gaps for |ports for |placeholders for )?(.+?)",
        r"(?:what|which) (?:levels|ports|implementations|placeholders) (?:does |are there for |exist for |are missing for )(.+?)(?: have)?",
        r"(.+?) (?:across|at|on) (?:all |every )?(?:abstraction )?levels?",
    )
    for pattern in queries:
        match = re.fullmatch(pattern, q)
        if match:
            name = re.sub(r" (?:across|at|on) (?:all |every )?(?:abstraction )?levels?$", "", match[1])
            key = target(entries, name)
            if key:
                return trace(entries, key)
    if q in ("who are you", "what can you do", "what are you", "how do you work"):
        return trace(entries, "pandora")
    return None
