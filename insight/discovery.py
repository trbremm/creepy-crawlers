"""Bounded hints from cited scripts. Static imports are not a build contract."""
import ast
from collections import deque
from pathlib import Path


def dependencies(name, entries):
    file = (entries.root / name).resolve()
    if not file.is_relative_to(entries.root) or file.stat().st_size > 1000000:
        raise ValueError("outside checkout or over 1 MB")
    if file.suffix != ".py":
        return []
    tree = ast.parse(file.read_bytes(), filename=name)
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(item.name for item in node.names)
        elif isinstance(node, ast.ImportFrom):
            prefix = list(Path(name).parts[:-node.level]) if node.level else []
            if node.module:
                prefix.extend(node.module.split("."))
            modules.add(".".join(prefix))
            modules.update(".".join([*prefix, item.name]) for item in node.names)
    return sorted({candidate for mod in modules if mod
                   for candidate in (mod.replace(".", "/")+".py", mod.replace(".", "/")+"/__init__.py")
                   if candidate in entries and candidate != name})


def discover(sources, entries, cache):
    roots = sorted({s for s in sources if isinstance(s,str) and s in entries
                    and entries[s].kind == "script"})
    queue = deque(roots)
    graph, skipped = {}, {}
    while queue and len(graph)<64:
        name = queue.popleft()
        if name in graph:
            continue
        if name not in cache:
            try:
                cache[name] = dependencies(name,entries), None
            except (OSError,ValueError,SyntaxError,RuntimeError) as error:
                cache[name] = [], str(error)
        graph[name], reason = cache[name]
        if reason:
            skipped[name] = reason
        queue.extend(graph[name])
    return dict(cited=roots, imports=graph, skipped=skipped,
                truncated=bool(set(queue)-set(graph)))
