"""Local language planning, bounded neural experiments and evidence review."""
from importlib import import_module
import hashlib
import json
from pathlib import Path

from . import creature
from .creature import PROJECTS, REFERENCES
from .registry import bind

MODEL = "Qwen3-1.7B Q8 local"
PLANNER = ("Choose one of the two options for this simulation. "
           "Reply with only the option name. No explanation, punctuation or code.")
REVIEWER = ("Review the supplied evidence independently. State the main limitation in two "
            "sentences. No evidence means no trial. Influence does not prove walking.")


def consult(role, prompt, limit=140, *, grammar=None, timeout=None):
    from . import growth
    # Observe availability only. Keep the model context and actual answer untouched.
    outcome = "error"
    try:
        answer = _consult(role, prompt, limit, grammar=grammar, timeout=timeout)
        outcome = "answered"
        return answer
    except TimeoutError:
        outcome = "timeout"
        raise
    finally:
        growth.note("hive", "consult", outcome)


def _consult(role, prompt, limit, *, grammar, timeout):
    from agent_shelf.dish.words import complete
    options = {} if grammar is None else {"grammar":grammar}
    if timeout is not None:
        options["timeout"] = timeout
    answer = complete(role, prompt, 12 if role == PLANNER else limit, **options)
    if not answer.strip():
        raise ValueError("Empty local response")
    return answer


def selection(plan, choices):
    line = plan.strip().split("\n", 1)[0].lower().replace("*", "").replace("`", "")
    key = line.removeprefix("key:").strip()
    if key not in choices:
        raise ValueError("Unrecognized objective. No experiment executed. See plan.json.")
    return key


def model_hash():
    path = creature.ROOT/"agent_shelf/dish/.venv/models/qwen.gguf"
    with path.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def save(out, name, value):
    with (out / (name+".json")).open("x", encoding="utf-8") as f:
        json.dump(value, f, allow_nan=False, indent=None if name == "traces" else 2)


def planning(context, choices):
    if choices:
        names = " or ".join(choices)
        options = "\n".join(f"{key} = {description}" for key, description in choices.items())
        return f"Goal: {context['request']}\n{options}\nWhich sense to test first? Answer {names}."
    return json.dumps(dict(goal=context["request"], operation=context["operation"],
                           contract=context["contract"], sources=context["ports"],
                           objectives=choices))


def reviewing(context, plan, evidence):
    return json.dumps(dict(goal=context["request"], plan=plan, evidence=evidence))


def run(entries, operation, request, out, experiment=False, ask=None):
    spec = entries.registry.record(operation)
    op = spec["operation"]
    if experiment and op in REFERENCES:
        raise ValueError("Reference only. Use pandora grow with the original goal.")
    if experiment and op not in PROJECTS:
        raise ValueError(f"No live hive adapter for {op}. Omit --experiment for advice only.")
    if experiment and ask is not None:
        raise ValueError("A live run requires the local hive")
    if not request.strip():
        raise ValueError("Missing owner goal")
    ask = ask or consult
    project = import_module(PROJECTS[op]) if experiment else None
    packet = {level: bind(entries, op, level, request)["port"] for level in spec["ports"]}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    context = dict(model=MODEL, operation=op, request=request, contract=spec["contract"],
                   ports=packet, experiment=experiment)
    if project:
        context.update(sources=creature.sources(project), model_sha256=model_hash())
    save(out, "request", context)
    choices = project.OBJECTIVES if project else {}
    brief = planning(context, choices)
    planner = PLANNER if project else "Plan a small experiment. State a measure and control. No code."
    plan = ask(planner, brief)
    save(out, "plan", dict(system=planner, prompt=brief, answer=plan))
    print("Local plan:", plan, flush=True)
    evidence = None
    if project:
        key = selection(plan, choices)
        evidence, raw = creature.measure(project, key)
        save(out, "traces", raw)
        save(out, "evidence", evidence)
    record = reviewing(context, plan, evidence)
    review = ask(REVIEWER, record)
    save(out, "review", dict(system=REVIEWER, prompt=record, answer=review))
    print("Local review:", review, flush=True)
    if project:
        receipt = verify(out, creating=True)
        save(out, "verified", receipt)
        print(json.dumps(receipt))
    return evidence


def verify(out, *, creating=False):
    """Rebuild the live traces offline. Never ask a model to certify its own work."""
    out = Path(out)
    def read(name):
        return json.loads((out/(name+".json")).read_bytes())
    context = read("request")
    op = context.get("operation")
    if op == "pandora/t1.py":
        from . import t1
        return t1.verify(out)
    plan, review, evidence = map(read, ("plan", "review", "evidence"))
    if op not in PROJECTS or context.get("experiment") is not True:
        raise ValueError("Unregistered experiment")
    project = import_module(PROJECTS[op])
    if (context.get("model") != MODEL or context.get("model_sha256") != model_hash()
            or context.get("sources") != creature.sources(project)):
        raise ValueError("Supplier changed or missing")
    if (plan["system"] != PLANNER or plan["prompt"] != planning(context, project.OBJECTIVES)
            or review["system"] != REVIEWER or not review["answer"].strip()
            or review["prompt"] != reviewing(context, plan["answer"], evidence)):
        raise ValueError("Broken request, plan or review chain")
    choice = selection(plan["answer"], project.OBJECTIVES)
    if choice != evidence["choice"] or creature.digest(read("traces")) != evidence["trace_sha256"]:
        raise ValueError("Plan or trace mismatch")
    receipt = dict(operation=op, path="verified", behavior="untested", choice=choice,
                   record_sha256=creature.digest([context, plan, evidence, review]))
    if not creating and read("verified") != receipt:
        raise ValueError("Record changed")
    repeated, _ = creature.measure(project, choice)
    if repeated != evidence:
        raise ValueError("Live replay mismatch")
    return receipt

