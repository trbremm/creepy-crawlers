"""Find the smallest vocabulary supporting all paired trace programs."""
from functools import lru_cache
from itertools import product
import json

from . import interpreter, primitive

VERSION = "trace-language-v1"
TOKENS = tuple(dict.fromkeys(token for part in (*primitive.STAGES, *primitive.selectors())
                             for token in part))


def words(gene):
    return (*gene["selector"], *gene["stages"])


def mask(tokens):
    return sum(1 << TOKENS.index(t) for t in set(tokens))


@lru_cache(maxsize=1)
def catalogue():
    """Enumerate the original grammar, retaining all matching implementations."""
    execute = interpreter.runner()
    result = []
    for name in primitive.GRIDS:
        trials = [(r, k, primitive.reference(r, name, k))
                  for r, k in primitive.synthesis_cases(name)]
        matches = []
        for stages, selector in product(product(*primitive.STAGES), primitive.selectors()):
            gene = dict(name=name, stages=stages, selector=selector)
            if all(execute(gene, r, k) == target for r, k, target in trials):
                matches.append((mask(words(gene)), tuple(selector), stages))
        if not matches:
            raise ValueError(f"No program for {name}")
        result.append((name, tuple(sorted(matches, key=lambda x: len(x[1])))))
    return tuple(result)


def missing(active):
    return [name for name, options in catalogue()
            if not any(required & active == required for required, _, _ in options)]


def select(active):
    result = {}
    for name, options in catalogue():
        for required, selector, stages in options:
            if required & active == required:
                result[name] = dict(selector=list(selector), stages=list(stages))
                break
        else:
            raise ValueError(f"Missing instructions for {name}")
    return result


@lru_cache(maxsize=1)
def viable():
    # Each union is sufficient for every program considered so far.
    # Supersets cannot improve the vocabulary minimum.
    frontier = {0}
    for _, options in catalogue():
        frontier = {active | needed for active in frontier for needed, _, _ in options}
    return tuple(sorted(frontier))


def derive(proposal):
    if proposal not in TOKENS:
        raise ValueError("Invalid instruction proposal")
    full = (1 << len(TOKENS))-1
    trial = full ^ mask([proposal])

    def cost(active):
        length = sum(len(words(g)) for g in select(active).values())
        return active.bit_count(), length, bool(active & mask([proposal])), active

    candidates = viable()
    if not missing(trial):
        candidates += (trial,)
    best = min(candidates, key=cost)
    enabled = [t for t in TOKENS if best & mask([t])]
    return dict(version=VERSION, proposal=proposal, proposal_loses=missing(trial),
                enabled=enabled, programs=select(best),
                ablations={t: missing(best ^ mask([t])) for t in enabled})


def propose(source, ask):
    return ask("Choose one instruction to omit while retaining every trace operation. "
               "Each operation can be reprogrammed. Selectors keep or drop conjunctions. "
               "first means first row, seen means previously encountered, all passes every row. "
               "Reply with one instruction name.",
               json.dumps({n: words(g) for n, g in source.items()}), 16,
               grammar="root ::= " + " | ".join(map(json.dumps, TOKENS))).strip()


def location():
    path = primitive.SHELF / "instructions" / "trace.json"
    if primitive.SHELF.is_symlink() or path.parent.is_symlink() or path.is_symlink():
        raise ValueError("Redirected instruction shelf")
    return path


def read():
    path = location()
    if not path.exists():
        return None
    gene = json.loads(path.read_text(encoding="utf8"))
    if not isinstance(gene, dict) or gene != derive(gene.get("proposal")):
        raise ValueError("Altered or stale instruction genome")
    return gene


def develop(ask=None):
    """Check original programs, derive or audit the language, then link replacements."""
    with interpreter.session(ask):
        return _develop(ask)


def _develop(ask):
    gene = read()
    cold = gene is None
    if cold and not ask:
        raise ValueError("Missing instruction set. Run methods --instructions --grow")
    source = primitive.replay(ask)
    if cold:
        gene = derive(propose(source, ask))
    programs = {}
    for name, original in source.items():
        program = {**original, **gene["programs"][name]}
        if not set(words(program)).issubset(gene["enabled"]):
            raise ValueError("Program uses a disabled instruction")
        programs[name] = primitive.verify(name, program)
    if cold:
        path = location()
        path.parent.mkdir(exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(gene, out, indent=2)
            out.write("\n")
    return gene, programs
