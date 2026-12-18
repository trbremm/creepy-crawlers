"""Index the checkout without importing experiments."""
from collections import Counter
from dataclasses import dataclass, asdict
from functools import cached_property
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DICTIONARY = {
    "pandora/EAT.md": "Eat knowledge, digest dictionary relations and context into a Genesis genome.",
    "pandora/DISTINCTION.md": (
        "What distinction was lost? Aurora grip exposure, Genesis replay addresses, "
        "hive lesson choices, compression collision and receiver observations."
    ),
}
FLOWS = {
    "SPAWN": ("SPAWN.md", "Direct an investigation or build something locally."),
    "PROJECT": ("PROJECT.md", "Use or create a project and reuse or build Pandora capabilities."),
    "NEWS": ("NEWS.md", "Get a read-only research briefing."),
    "NEXT": ("NEXT.md", "Take one practical step."),
    "ADINFINITUM": ("ADINFINITUM.md", "Follow a line through successive verified steps."),
    "SANDBOX": ("SANDBOX_MANAGER.md", "Try an independent investigation and audit."),
    "PROMOTE": ("PROMOTE.md", "Update the website and books locally with five roles."),
    "RESEARCH": ("RESEARCH_MANAGER.md", "Coordinate specialists and push a dedicated branch by default."),
}
RUNTIMES = {".py": "python", ".js": "node", ".mjs": "node", ".cjs": "node",
            ".ps1": "pwsh", ".sh": "bash"}
KINDS = {**dict.fromkeys(RUNTIMES, "script"), ".md": "guide", ".board": "board",
         ".prompt": "prompt", ".html": "page", ".diagram": "diagram"}
SKIP = {"node_modules", "__pycache__", "venv", "local"}
TOOLS = {
    "log": ("log/show.py", "List research days or pass a date to read one."),
    "queue": ("lab.py", "Manage lab assignments. Use list to see the queue."),
    "director": ("spawn/director.py", "Survey the local research notebook."),
    "compose": ("agent_shelf/compose.py", "Compile a text board into instructions."),
    "workflow": ("agent_shelf/workflow.py", "Inspect the local workflow pilot."),
    "treasury": ("agent_shelf/treasury.py", "Inspect the research budget."),
}


@dataclass(frozen=True)
class Entry:
    name: str
    kind: str
    path: str
    description: str = ""

    def command(self):
        if self.kind == "module":
            return [sys.executable, "-m", self.name]
        if self.kind == "board":
            return [sys.executable, "agent_shelf/compose.py", self.path]
        if self.kind not in ("script", "tool"):
            return []
        runtime = RUNTIMES[Path(self.path).suffix]
        if runtime == "python":
            return [sys.executable, self.path]
        if runtime == "pwsh":
            return [shutil.which("pwsh") or "powershell", "-File", self.path]
        return [runtime, self.path]

    def info(self):
        cmd = self.command()
        if cmd and cmd[0] == sys.executable:
            cmd[0] = "python"
        return dict(asdict(self), argv=cmd)


def paths(root):
    if (root / ".git").exists() and shutil.which("git"):
        data = subprocess.check_output(
            ["git", "ls-files", "-zc", "--others", "--exclude-standard"], cwd=root)
        yield from data.decode("utf-8").split("\0")
        return
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP]
        for file in files:
            yield (Path(folder, file).relative_to(root)).as_posix()


class Catalog(dict):
    """A snapshot. Rebuild to pick up newly added sources."""

    def __init__(self, root):
        super().__init__()
        self.root = root

    @cached_property
    def registry(self):
        from .registry import Registry
        return Registry(self)


def kind_for(path):
    if path.endswith(".json"):
        if path.startswith("library/parts/"):
            return "checkpoint"
        if (path.startswith(("volumes/boards/", "volumes/examples/", "volumes/recipes/",
                             "volumes/robots/")) or path in ("gestalt/decision.json", "pandora/difference.json")):
            if not path.endswith((".compiled.json", ".replay.json", ".weights.json")):
                return "circuit"
    return KINDS.get(Path(path).suffix)


def catalog(root=ROOT):
    root = root.resolve()
    entries = Catalog(root)
    directories = {}
    for path in paths(root):
        if not path or path.startswith(".") or "/." in path:
            continue
        file = Path(path)
        kind = kind_for(path)
        if not kind or SKIP.intersection(file.parts):
            continue
        if file.parent not in directories:
            folder = root / file.parent
            names = set()
            if folder.is_dir() and folder.resolve().is_relative_to(root):
                with os.scandir(folder) as files:
                    names = {f.name for f in files if f.is_file(follow_symlinks=False)}
            directories[file.parent] = names
        if file.name not in directories[file.parent]:
            continue
        entries[path] = Entry(path, kind, path)
        if file.name == "__main__.py" and file.parent.parts:
            name = ".".join(file.parent.parts)
            entries[name] = Entry(name, "module", path, "Python package entry point")
    for path, terms in DICTIONARY.items():
        if path in entries:
            entries[path] = Entry(path, "guide", path, terms)
    for name, (path, description) in FLOWS.items():
        if path in entries:
            entries[name] = Entry(name, "workflow", path, description)
    for name, (path, description) in TOOLS.items():
        if path in entries:
            entries[name] = Entry(name, "tool", path, description)
    return entries


def search(entries, query="", kind=None, *, trace=None):
    words = query.lower().split()
    def score(entry):
        name = entry.name.lower()
        return (name != query.lower(), entry.kind not in ("workflow", "module", "tool"),
                not name.startswith(query.lower()), len(name), name)
    index = getattr(entries, "search_index", None)
    if index is not None:
        matches = index.matches(words, kind)
    else:
        matches = (e for e in entries.values() if (not kind or e.kind == kind)
                   and all(w in (e.name + " " + e.description).lower() for w in words))
    hits = sorted(matches, key=score)
    if not words or len(hits) <= 8:
        return hits
    # Exact names and command aliases retain their existing priority.
    pinned = next((i for i, e in enumerate(hits) if all(score(e)[:2])), len(hits))
    if pinned >= 8:
        return hits
    from .einstein import spread
    ranked, stats = spread(hits[pinned:], 8 - pinned)
    if trace is not None:
        trace.update(stats, pinned=pinned)
    return hits[:pinned] + ranked


def dependencies():
    from .it import dependencies
    return dependencies()


def doctor(entries, release=False):
    report = {
        "python": sys.version.split()[0],
        "storage_check": "python -m pandora maintenance --dry-run",
        "counts": dict(sorted(Counter(e.kind for e in entries.values()).items())),
        "missing_workflows": sorted(FLOWS.keys() - entries.keys()),
        **dependencies(),
    }
    if release:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")
        report["revision"] = git("rev-parse", "HEAD").strip()
        committed = set(git("ls-tree", "-r", "--name-only", "-z", "HEAD").split("\0"))
        changed = set(git("diff", "--name-only", "-z", "HEAD", "--").split("\0"))
        current = {e.path for e in entries.values()}
        report["only_local"] = sorted(current - committed)
        report["changed_or_deleted"] = sorted(p for p in changed if kind_for(p))
    return report


def brief(entries, name, request):
    name = name.upper()
    if name not in FLOWS:
        raise ValueError("Unknown workflow. Try list --kind workflow.")
    path, _ = FLOWS[name]
    if name not in entries or "AGENTS.md" not in entries:
        raise ValueError(f"{name} requires {path} and AGENTS.md in this checkout.")
    return f"{name}: {request.strip()}"


def preview(entry, limit=1800):
    file = (ROOT / entry.path).resolve()
    if not file.is_relative_to(ROOT):
        raise ValueError("Outside this checkout.")
    with file.open(encoding="utf-8-sig", errors="replace") as stream:
        return stream.read(limit).strip()


NO_MATCH = "No matches here. Try a shorter topic, “workflows” or “doctor”."
SUGGESTION = "Possible match from reviewed phrases. To inspect it, type "


def reply(entries, message, previous=(), *, routes=None):
    """Return display text and explicit choices for the next turn."""
    text = message.strip()
    lower = text.lower().rstrip("?")
    name, sep, body = text.partition(":")
    if sep and name.upper() in FLOWS:
        return brief(entries, name, body), []
    from .language import route
    ordinal = re.fullmatch(r"(?:please )?(?:show|open|read|pick)(?: me)? (?:the )?(first|second|third|fourth|fifth|sixth|seventh|eighth)(?: one| result| option)?", lower)
    if ordinal:
        lower = str("first second third fourth fifth sixth seventh eighth".split().index(ordinal[1])+1)
    direct = re.sub(r"^(?:open|read|show|inspect) ", "", text, flags=re.I)
    if lower not in ("doctor", "recent") and direct not in entries and not ordinal:
        routed = route(entries, text)
        if routed is not None:
            return routed
    if lower in ("help", "hi", "hello", "start", "what can i do"):
        return ("Search by topic, read a file or prepare a workflow brief. "
                "Try “find fly”, then “show 2”. Ask “How does Pandora work?” or “Replay reviewer 010”. "
                "Type NEWS: fly for a copyable brief.", [])
    if lower in ("doctor", "status", "check setup", "check my setup"):
        report = doctor(entries)
        lines = [f"Python {report['python']} · {len(entries)} entries"]
        for key in ("optional_commands", "optional_packages"):
            lines.append("Optional · " + ", ".join(
                f"{k} {'found' if v else 'missing'}" for k, v in report[key].items()))
        if report["missing_workflows"]:
            lines.append("Missing guides · " + ", ".join(report["missing_workflows"]))
        lines.append("Ask Project IT about system capabilities.")
        return "\n".join(lines), []
    if lower in ("recent", "recent notes", "latest", "what's new"):
        notes = sorted((n for n in entries if re.match(r"log/20\d\d-", n) and n.endswith(".md")),
                       reverse=True)
        return "Most recent research notes", notes[:8]
    match = re.fullmatch(r"(?:show |open |read )?(\d+)", lower)
    if match:
        i = int(match[1])
        if not 1 <= i <= len(previous):
            raise ValueError("Choose a number from the last results.")
        text = previous[i-1]
    key = re.sub(r"^(?:open|read|show|inspect) ", "", text, flags=re.I)
    entry = entries.get(key) or entries.get(key.upper())
    if entry:
        if entry.kind == "workflow":
            return (f"{entry.description}\nType {entry.name}: followed by your brief.",
                    [entry.path])
        cmd = f"python -m pandora run {entry.name}\n\n" if entry.command() else ""
        return f"{entry.path}\nTrace with levels {entry.name}\n{cmd}{preview(entry)}", []
    query = re.sub(r"^(?:how (?:can|do) i |can you |please |show me |find |search |list |about |tell me about |the |all )+",
                   "", lower).strip()
    page = re.search(r" page (\d{1,5})$", query)
    offset = max(0, int(page[1]) - 1) * 8 if page else 0
    topic = query[:page.start()] if page else query
    query = topic
    kind = None
    for k in ("workflow", "module", "tool", "checkpoint", "circuit", *sorted(set(KINDS.values()))):
        if re.search(rf"\b{k}s?\b", query):
            kind = k
            query = re.sub(rf"\b{k}s?\b( for| about)?", "", query).strip()
            break
    trace = {}
    hits = search(entries, query, kind, trace=trace)
    if not hits:
        words = re.findall(r"[\w.-]+", query)
        noise = set("a an and are available can could do does for from have help i in is me my of on please related that the there to use we what where which with would you find show search about".split())
        terms = " ".join(w for w in words if w not in noise)
        if terms or kind:
            hits = search(entries, terms, kind, trace=trace)
    if not hits:
        if kind == "workflow":
            return "No matching workflow guides in this checkout. Try doctor for missing guides.", []
        if routes is None:
            routes = getattr(entries, "routes", {})
        if routes:
            from .learn import normalize, suggest
            from .language import trace as describe_route
            target = routes.get(normalize(text))
            if target:
                return describe_route(entries, target)
            if getattr(entries, "suggest", False):
                guess = suggest(routes, text)
                if guess:
                    operation, examples = guess
                    return (SUGGESTION + f"levels {operation}"
                            + "\nBased on " + ", ".join(repr(p) for p in examples)), []
        return NO_MATCH, []
    if offset >= len(hits):
        return "Past the last result. Try the first page.", []
    summary = f"Showing {offset+1}–{min(len(hits), offset+8)} of {len(hits)} matches"
    if trace and not offset:
        summary += f"\nEinstein spread {trace['admitted']} choices across {trace['folders']} folders (k={trace['k']:g})."
    if len(hits) > offset + 8:
        summary += f"\nFor more, type “{topic} page {offset//8 + 2}”."
    return summary, [e.name for e in hits[offset:offset+8]]
