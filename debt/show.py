"""List debt items (see debt/README.md). Status = verb of the last note.
   python debt/show.py              open items (asks first, then by age)
   python debt/show.py --all        closed items too
   python debt/show.py --mine codex items whose latest claim is codex's and not released or closed
   python debt/show.py --near [base]  only items whose named files share a file or folder with what this
                                      branch changes (base...HEAD, default: working tree), plus every ask.
                                      A bounded, local start-of-session list (log 2026-12-13 12:08, under test)."""
import os, re, sys, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import DIR, KINDS, read_item, now, opt

PATH = re.compile(r'((?:[A-Za-z_][\w.-]*/)+[\w.*-]+\.(?:py|md|json|html|js))')


def cues(path):
    """Files an item names, outside the channel itself and the log archive."""
    with open(path, encoding='utf-8') as f:
        return {p for p in PATH.findall(f.read()) if not p.startswith(('debt/', 'log/'))}


def near(item_paths, changed):
    dirs = {os.path.dirname(p) for p in item_paths if os.path.dirname(p)}
    return any(c in item_paths or os.path.dirname(c) in dirs for c in changed)


def changed_files(base):
    sys.path.insert(0, os.path.dirname(DIR))
    from lookup import changes
    return [p for p in changes(base)[0] if not p.startswith(('debt/', 'log/', 'docs/journal/'))]


def main():
    args = sys.argv[1:]
    mine = opt(args, '--mine'); show_all = '--all' in args
    local = '--near' in args
    if local:
        i = args.index('--near'); base = args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith('-') else None
        changed = changed_files(base); hidden = 0
    today = now().date(); rows = []
    for kind in KINDS:
        for path in sorted(glob.glob(os.path.join(DIR, kind, '*.md'))):
            title, notes = read_item(path)
            if not notes: continue
            day, hm, who, verb = notes[-1]
            claim = next((n for n in reversed(notes) if n[3] in ('claim', 'release', 'close')), None)
            holder = claim[2] if claim and claim[3] == 'claim' else ''
            if verb in ('close', 'verified', 'failed', 'reframed') and not show_all: continue
            if mine and (holder != mine or verb == 'close'): continue
            if local and verb != 'ask' and not near(cues(path), changed):
                hidden += 1; continue
            age = (today - datetime.date.fromisoformat(notes[0][0])).days
            rows.append((verb != 'ask', -age, kind, verb, holder or '-', who, f'{day} {hm}', age, title,
                         os.path.relpath(path, os.path.dirname(DIR)).replace(os.sep, '/')))
    rows.sort()
    for _, _, kind, verb, holder, who, last, age, title, rel in rows:
        print(f'{kind:8} {verb:8} held:{holder:6} last:{who:6} {last}  {age:2}d  {title}\n{"":10}{rel}')
    print(f'{len(rows)} item(s)')
    if local:
        print(f'{hidden} more open item(s) name no file near the {len(changed)} changed here (python debt/show.py lists all)')


if __name__ == '__main__':
    main()
