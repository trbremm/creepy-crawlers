"""Report Council research assistance from explicit, versioned attestations."""
import json
from pathlib import Path

FOUNDING_MEMBERS = ("Cajal", "Chomsky", "Darwin", "Einstein", "Gauss", "Mendel",
           "Mozart", "Oppenheimer", "Turing")
BEFORE_TODDLER = (*FOUNDING_MEMBERS, "BrownianMotion")
BEFORE_THIAGO = (*BEFORE_TODDLER, "Toddler")
BEFORE_HISTORIAN = (*BEFORE_THIAGO, "Thiago")
MEMBERS = (*BEFORE_HISTORIAN, "Historian")
THIAGO_INTAKE = "2026-12-18-0909.json"
TODDLER_INTAKE = "2026-12-18-0830.json"
# A later addition cannot be absent from a round held before it joined.
FROZEN_ROSTERS = {
    "2026-12-17-2130.json": FOUNDING_MEMBERS,
    "2026-12-17-2150.json": FOUNDING_MEMBERS,
}
DIRECTORY = Path(__file__).parent / "dependence"
CHOICES = {
    "gpt": ("used", "none", "unknown"),
    "other_help": ("used", "none", "unknown"),
    "runtime": ("local", "gpt", "other_remote", "unknown", "n/a"),
    "result": ("pass", "fail", "pending", "unknown"),
}


def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Supply a nonempty list of assignments")
    seen = set()
    for row in rows:
        fields = {"member", "task", "gate", "evidence", "gpt_turns", *CHOICES}
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError(f"Expected {sorted(fields)}")
        for key in ("member", "task", "gate", "evidence"):
            value = row[key]
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"Missing or malformed {key}")
        if row["member"] not in MEMBERS or row["task"] in seen:
            raise ValueError("Unknown member or duplicate task")
        seen.add(row["task"])
        for key, allowed in CHOICES.items():
            if row[key] not in allowed:
                raise ValueError(f"Invalid {key}")
        turns = row["gpt_turns"]
        if turns is not None:
            if type(turns) is not int or turns < 0 or row["gpt"] != ("used" if turns else "none"):
                raise ValueError("Inconsistent GPT turn count")
        if row["gpt"] == "none" and (turns != 0 or row["runtime"] in ("unknown", "gpt")):
            raise ValueError("GPT-free requires zero turns and known non-GPT runtime")
        if row["runtime"] == "gpt" and row["gpt"] != "used":
            raise ValueError("GPT runtime counts toward the whole assignment")


def summary(rows):
    n = len(rows)
    def count(field, value):
        return sum(r[field] == value for r in rows)

    free = [r for r in rows if r["result"] == "pass" and r["gpt"] == "none"]
    local = sum(r["runtime"] in ("local", "n/a") and r["other_help"] == "none" for r in free)
    turns = [r["gpt_turns"] for r in rows if r["gpt_turns"] is not None]
    return dict(assignments=n, passed=count("result", "pass"), failed=count("result", "fail"),
                pending=count("result", "pending"), unknown_result=count("result", "unknown"),
                gpt_assisted=count("gpt", "used"), unknown_gpt=count("gpt", "unknown"),
                gpt_free_passes=len(free), gpt_free_pass_pct=round(100*len(free)/n, 2) if n else None,
                local_unassisted_passes=local, other_help=count("other_help", "used"),
                unknown_other_help=count("other_help", "unknown"),
                gpt_runtime=count("runtime", "gpt"), other_remote=count("runtime", "other_remote"),
                local_runtime=count("runtime", "local"),
                unknown_runtime=count("runtime", "unknown"), measured_turn_rows=len(turns),
                total_gpt_turns=sum(turns) if n and len(turns) == n else None)


def report(rows, previous=None, *, roster=MEMBERS):
    validate(rows)
    if any(row["member"] not in roster for row in rows):
        raise ValueError("Assignment outside the frozen roster")
    groups = {m: [r for r in rows if r["member"] == m] for m in roster}
    result = dict(council=summary(rows), missing_members=[m for m in groups if not groups[m]],
                  members={m: summary(group) for m, group in groups.items()}, comparison=None)
    if previous is not None:
        validate(previous)
        def slate(batch):
            return {(r["member"], r["task"], r["gate"]) for r in batch}
        if slate(previous) != slate(rows):
            result["comparison"] = {"status": "different slate or quality gate"}
            return result
        before, after = summary(previous), result["council"]
        if any(r["result"] not in ("pass", "fail") or r["gpt"] == "unknown"
               for r in previous + rows):
            result["comparison"] = {"status": "incomplete"}
        else:
            passed = {r["task"] for r in rows if r["result"] == "pass"}
            lost = sorted(r["task"] for r in previous if r["result"] == "pass" and r["task"] not in passed)
            delta = after["gpt_free_passes"] - before["gpt_free_passes"]
            result["comparison"] = dict(
                status="quality regression" if lost else "comparable", lost_passes=lost,
                gpt_free_pass_delta_pp=None if lost else round(100*delta/len(rows), 2),
                previous=before)
    return result


def read_round(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def roster_for(name):
    # Closed rounds can arrive from another worktree after a member joins.
    if name in FROZEN_ROSTERS:
        return FROZEN_ROSTERS[name]
    if name[:4].isdigit() and name < TODDLER_INTAKE:
        return BEFORE_TODDLER
    if name[:4].isdigit() and name < THIAGO_INTAKE:
        return BEFORE_THIAGO
    if name[:4].isdigit() and name < "2026-12-18-2059.json":
        return BEFORE_HISTORIAN
    return MEMBERS


def run(current=None, baseline=None):
    files = sorted(DIRECTORY.glob("*.json"))
    if current is None:
        current = files[-1]
        if baseline is None and len(files) > 1:
            baseline = files[-2]
    return dict(current=current.name, baseline=baseline.name if baseline else None,
                **report(read_round(current), read_round(baseline) if baseline else None,
                         roster=roster_for(current.name)))
