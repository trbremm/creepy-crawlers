import argparse
import ast
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HOME = Path(__file__).resolve().parent
ROOT = HOME.parent
CACHE = HOME / "__pycache__" / "map.json"
STEPS = ["reverse-imports", "attach-contracts", "select-unittest", "flag-scripts", "review"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def scan(data, path):
    """Keep syntax facts independent of which other modules exist."""
    try:
        tree = ast.parse(data, filename=path)
    except (SyntaxError, ValueError, UnicodeError) as exc:
        return {"error": str(exc)}
    symbols, imports, dynamic = {}, [], []
    definitions = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    for node in tree.body:
        if isinstance(node, definitions):
            symbols[node.name] = node.lineno
            if isinstance(node, ast.ClassDef):
                for member in node.body:
                    if isinstance(member, definitions):
                        symbols[node.name + "." + member.name] = member.lineno
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend([0, item.name, [], node.lineno] for item in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append([node.level, node.module or "",
                            [item.name for item in node.names], node.lineno])
        elif isinstance(node, ast.Call):
            name = getattr(node.func, "id", getattr(node.func, "attr", ""))
            if name in ("__import__", "import_module", "exec", "eval"):
                dynamic.append(node.lineno)
    return dict(symbols=symbols, imports=imports, dynamic=dynamic,
                entry=any(isinstance(n, ast.If) and "__name__" in ast.unparse(n.test)
                          and "__main__" in ast.unparse(n.test) for n in tree.body))


def observe():
    version = [digest(Path(__file__).read_bytes()), sys.version]
    try:
        cache = read(CACHE)
        old = cache["files"] if cache["version"] == version else {}
    except (OSError, ValueError, KeyError, TypeError):
        old = {}
    files, changed, errors = {}, [], {}
    names = set(git("ls-files", "-co", "--exclude-standard", "-z").split("\0")) - {""}
    for path in sorted(names):
        parts = path.split("/")
        if parts[0] == "architect" or (parts[0].startswith(".") and parts[0] != ".github"):
            continue
        file = ROOT / path
        if file.suffix not in {".py", ".md", ".js", ".cjs", ".mjs", ".html",
                               ".diagram", ".yml", ".toml", ".ps1", ".cpp"} and path != "requirements.txt":
            continue
        try:
            if not file.is_file():
                errors[path] = "missing or not a file"
                continue
            if file.is_symlink() or (file.suffix == ".py" and not file.resolve().is_relative_to(ROOT)):
                raise ValueError("outside workspace or symbolic link")
            if file.suffix == ".py":
                data = file.read_bytes()
                sha = digest(data)
                if old.get(path, {}).get("sha") == sha:
                    row = old[path]
                else:
                    changed.append(path)
                    row = dict(sha=sha, **scan(data, path))
                if "error" in row:
                    errors[path] = row["error"]
            else:
                row = {}
            files[path] = row
        except (OSError, ValueError) as exc:
            errors[path] = str(exc)
    CACHE.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=CACHE.parent, delete=False) as tmp:
        json.dump(dict(version=version, files=files), tmp)
    Path(tmp.name).replace(CACHE)
    return files, dict(errors=errors, parsed=len(changed), removed=sorted(old.keys()-files.keys()),
                       changed_python=[p for p in changed if p in old])


def links(files):
    reverse = defaultdict(dict)
    for path, row in files.items():
        package = path.split("/")[:-1]
        edges, unknown, siblings = {}, [], {}
        for level, module, names, line in row.get("imports", []):
            prefix = package[:len(package)+1-level] if level else []
            base = "/".join(prefix + (module.split(".") if module else []))
            candidates = [base] + [base + "/" + name for name in names]
            if not level and package:
                sibling = "/".join(package + [base]) + ".py"
                if sibling in files and sibling != path:
                    siblings[sibling] = line
            found = False
            for candidate in candidates:
                for target in (candidate+".py", candidate+"/__init__.py"):
                    if target in files and level <= len(package):
                        found = True
                        if target != path:
                            edges[target] = reverse[target][path] = line
            if not found:
                unknown.append([line, "."*level + module, names])
        if path.endswith(".py"):
            row.update(dependencies=edges, external_or_unresolved=unknown, possible_siblings=siblings)
    return reverse


def script_candidates(files, paths):
    return {p: {k: line for k, line in row["possible_siblings"].items() if k in paths}
            for p, row in files.items() if any(k in paths for k in row.get("possible_siblings", {}))}


def closure(reverse, start):
    paths = {start: [start]}
    todo = deque([start])
    while todo:
        current = todo.popleft()
        for consumer in reverse[current]:
            if consumer not in paths:
                paths[consumer] = paths[current] + [consumer]
                todo.append(consumer)
    return paths


def contracts(files):
    records = read(HOME / "registry.json")
    for item in records:
        source = item["source"]
        if source in files and (ROOT/source).resolve().is_relative_to(ROOT):
            lines = (ROOT/source).read_text(encoding="utf-8").splitlines()
        else:
            lines = []
        item["line"] = next((i for i, line in enumerate(lines, 1) if item["quote"] in line), None)
        item["missing"] = sorted(set(item["paths"]+[source])-files.keys())
        if "test" in item:
            suite, symbol = item["test"].split("#")
            item["test_line"] = files.get(suite, {}).get("symbols", {}).get(symbol)
            if not item["test_line"]:
                item["missing"].append(item["test"])
        changed = []
        for path, sha in item.pop("fingerprints", {}).items():
            file = ROOT/path
            if path not in files or not file.resolve().is_relative_to(ROOT):
                changed.append(path)
            elif (files[path].get("sha") or digest(file.read_bytes())) != sha:
                changed.append(path)
        item["changed_since_evidence"] = changed
        item["status"] = "located" if item["line"] and not item["missing"] and not changed else "stale"
    return records


def touches(item, paths):
    return bool(set(item["paths"]+[item["source"], item.get("test","").split("#")[0]]) & set(paths))


def replay_status(files, report):
    changed = [p for p, sha in report["sha256"].items() if files.get(p, {}).get("sha") != sha]
    return dict(changed=changed, head=report["head"], scope=report["scope"],
                status="stale" if changed else "recorded inputs match",
                suites=report["suites"])


def compile_plan(genome, target, files, reverse, records):
    if (genome.get("steps") != STEPS or genome.get("id") != "volume-replay-v1"
            or genome.get("input") != "volumes/*.py"
            or genome.get("reach") not in ("direct", "transitive")
            or genome.get("evidence") not in ("relations-replay", "none")):
        raise ValueError("unsupported operation, input or order")
    if target not in files or Path(target).parent.as_posix() != "volumes" or not target.endswith(".py"):
        raise ValueError("expected an indexed volumes/*.py input")
    if "error" in files[target]:
        raise ValueError(files[target]["error"])
    paths = closure(reverse, target)
    if genome["reach"] == "direct":
        paths = {p: chain for p, chain in paths.items() if len(chain) <= 2}
    relevant = [r for r in records if touches(r, paths)]
    suites = {p: chain for p, chain in paths.items() if Path(p).name.startswith("test_")
              and all(part.isidentifier() for part in p[:-3].split("/"))
              and any(".test_" in s for s in files[p].get("symbols", {}))}
    scripts = {p: chain for p, chain in paths.items() if Path(p).name.startswith("check_")}
    direct = [r["id"] for r in relevant if touches(r, [target])]
    gaps = []
    if not suites:
        gaps.append("No class-based test consumer found")
    if not direct:
        gaps.append("No direct contract")
    possible = script_candidates(files, paths)
    if scripts or possible:
        gaps.append("Review standalone checks and prerequisites separately")
    if any(r["status"] == "stale" for r in relevant):
        gaps.append("Recheck registry addresses and evidence")
    if any("error" in row for row in files.values()):
        gaps.append("Incomplete Python parse")
    replay, priority = None, set()
    if genome["evidence"] == "relations-replay" and target == "volumes/relations.py":
        replay = replay_status(files, read(HOME/"replay.json"))
        if replay["changed"] or any(r["id"] == "CUT" and r["status"] == "stale" for r in relevant):
            gaps.append("Replay stale")
        else:
            priority = {"volumes/test_" + n + ".py" for n, r in replay["suites"].items()
                        if r["success"] and r["calls"]}
    order = sorted(suites, key=lambda p: (p not in priority, len(suites[p]), p))
    return dict(genome=genome, preview=True, input=target, sha=files[target]["sha"],
                direct_contracts=direct, contracts=relevant, suites=suites, gaps=gaps,
                standalone=scripts, possible_script_consumers=possible, historical_replay=replay,
                argv=[["python", "-S", "-m", "unittest", p[:-3].replace("/", ".")]
                      for p in order],
                review="Inspect fixtures, dynamic imports, script checks and side effects before running.")


def query(command, key):
    files, diagnostics = observe()
    reverse = links(files)
    records = contracts(files)
    result = dict(head=git("rev-parse","HEAD").strip(), diagnostics=diagnostics)
    if command == "observe":
        result.update(areas=Counter(p.split("/")[0] if "/" in p else "." for p in files),
                      formats=Counter(Path(p).suffix for p in files),
                      entry_points=[p for p, r in files.items() if r.get("entry")],
                      registry={r["id"]:r["status"] for r in records},
                      replay=replay_status(files, read(HOME/"replay.json"))["status"])
    elif command == "find":
        q = key.casefold()
        result.update(contracts=[r for r in records if q in json.dumps(r).casefold()],
                      experience=[e for e in read(HOME/"experience.json") if q in json.dumps(e).casefold()],
                      files=[p for p in files if q in p.casefold()],
                      definitions=[f"{p}:{line} {name}" for p,r in files.items()
                                   for name,line in r.get("symbols",{}).items() if q in name.casefold()])
    elif command == "plan":
        result.update(compile_plan(read(HOME/"genome.json"), key, files, reverse, records))
    elif command == "requirements":
        result.update(contracts=records)
    elif key in files:
        paths = closure(reverse, key)
        result.update(path=key, facts=files[key], consumers=reverse[key],
                      possible_script_consumers=script_candidates(files, paths),
                      history=git("log","-4","--format=%h %s","--",key).splitlines(),
                      impact=paths, contracts=[r for r in records if touches(r, paths)])
    else:
        raise ValueError("unknown path. Use find or inspect diagnostics for missing inputs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("observe", "requirements", "find", "impact", "plan"):
        cmd = commands.add_parser(name)
        if name in ("find", "impact", "plan"):
            cmd.add_argument("key")
    args = parser.parse_args()
    try:
        print(json.dumps(query(args.command, getattr(args, "key", None)), indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
