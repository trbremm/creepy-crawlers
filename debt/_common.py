"""Shared helpers for debt/new.py, note.py and show.py."""
import os, re, datetime

DIR = os.path.dirname(os.path.abspath(__file__))
KINDS = ('research', 'tech', 'pool')
# Who: any agent label, not a fixed list of models. `owner`, or `<agent>[:<session>]`, e.g. `codex`,
# `claude:960w6d`, `gemini:a1`. The pool's independence rule compares these labels (debt/pool.py).
AGENT = re.compile(r'^[a-z][a-z0-9_-]*(:[a-z0-9_.-]+)?$')
VERBS = ('open', 'ask', 'claim', 'answer', 'release', 'close', 'reopen')
# The verification pool (debt/pool/) adds a submit verb and three verdicts; see debt/pool.py.
POOL_VERBS = ('submit', 'verified', 'failed', 'reframed')
NOTE = re.compile(r'^### (\d{4}-\d\d-\d\d) (\d\d:\d\d) · ([\w.:-]+) · (\w+)\s*$', re.M)


def is_agent(who):
    return bool(who and AGENT.match(who))


def now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('Europe/Amsterdam'))
    except Exception:                       # no tz database (Windows without tzdata): the local clock
        return datetime.datetime.now()


def slug(title, n=48):
    s = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    return (s[:n].rsplit('-', 1)[0] if len(s) > n else s) or 'item'


def opt(args, name):
    """Remove '--name value' from args and return value (or None)."""
    if name in args:
        i = args.index(name); v = args[i + 1] if i + 1 < len(args) else None; del args[i:i + 2]; return v
    return None


def read_item(path):
    with open(path, encoding='utf-8') as f: body = f.read()
    title = body.splitlines()[0].lstrip('# ').strip() if body else os.path.basename(path)
    notes = NOTE.findall(body)              # [(day, hm, who, verb)], in file order
    return title, notes
