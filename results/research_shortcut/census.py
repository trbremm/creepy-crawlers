"""Census of how the RESEARCH: procedure (RESEARCH_MANAGER.md) was actually used.

Reads every log entry from 2026-12-13 on that names the Treasurer (the role only
that guide creates) and counts, per entry, what the roles did. Text counts only:
it cannot tell whether advice was good, only whether it left a trace.

    python results/research_shortcut/census.py            # table
    python results/research_shortcut/census.py --json     # per-entry rows
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ONE = re.compile(r"same agent|one agent|one session|one context|working alone|no sub-?agents|"
                 r"by the same agent|in one session|no separate agents", re.I)
T_YES = re.compile(r"treasurer[^.]{0,80}\b(fund|approv|support|allow|allocat|agree|gate passed|recommend|propos|suggest)", re.I)
T_NO = re.compile(r"treasurer[^.]{0,120}\b(refus|declin|reject|denied|shrink|shrank|cut the|advised against|"
                  r"recommended stopping|recommends stopping|stop adding|do not fund|not fund)", re.I)
ADV = re.compile(r"\b(blind|fresh|independent|external)\b[^.]{0,40}\b(adviser|specialist)", re.I)
CHANGED = re.compile(r"(after exchang|exchange added|adviser'?s? (control|numbers)|both included|"
                     r"changed (the )?(test|experiment|review order)|they requested|smallest useful challenge)", re.I)
LEDGER = re.compile(r"outstanding[^.]{0,40}2,614,784", re.I)
PRED_FAIL = re.compile(r"prediction[^.]{0,60}(failed|missed|wrong)|missed (latency )?prediction|below the planned|"
                       r"failed forecast|did not hold|was wrong|P\d[^.]{0,40}(failed|wrong)", re.I)
NEXT = re.compile(r"\bnext\b[^.]{0,20}\b(ask|try|compare|question)", re.I)
OWNER = re.compile(r"RESEARCH:", re.I)

rows = []
for f in sorted((ROOT / "log").glob("2026-12-1[34]/*.md")):
    t = f.read_text(encoding="utf-8", errors="replace")
    if not re.search(r"treasurer", t, re.I):
        continue
    rows.append(dict(
        entry=f"{f.parent.name}/{f.name}",
        who="claude" if re.search(r"claude:[a-z0-9]{6}", t) else "codex-style",
        one_agent=bool(ONE.search(t)),
        treasurer_yes=bool(T_YES.search(t)),
        treasurer_no=bool(T_NO.search(t)),
        blind_adviser=bool(ADV.search(t)),
        exchange_changed_test=bool(CHANGED.search(t)),
        ledger_line=bool(LEDGER.search(t)),
        prediction_failed=bool(PRED_FAIL.search(t)),
        next_question=bool(NEXT.search(t)),
        lesson_cited=bool(re.search(r"\bL\d{2,3}\b", t)),
        owner_shortcut=bool(OWNER.search(t)),
        words=len(t.split()),
    ))

if "--json" in sys.argv:
    print(json.dumps(rows, indent=1)); sys.exit()

def tab(name, sel):
    n = len(sel)
    if not n: return
    c = lambda k: sum(r[k] for r in sel)
    print(f"{name}: {n} entries")
    for k in ("one_agent", "treasurer_yes", "treasurer_no", "blind_adviser", "exchange_changed_test",
              "ledger_line", "prediction_failed", "next_question", "lesson_cited", "owner_shortcut"):
        print(f"  {k:24s} {c(k):3d} / {n}")
    print(f"  median words             {sorted(r['words'] for r in sel)[n//2]}")
tab("all", rows)
tab("claude-signed", [r for r in rows if r["who"] == "claude"])
tab("unsigned (Codex lab style)", [r for r in rows if r["who"] != "claude"])
