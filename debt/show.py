"""List debt items (see debt/README.md). Status = verb of the last note.
   python debt/show.py              open items (asks first, then by age)
   python debt/show.py --all        closed items too
   python debt/show.py --mine codex items whose latest claim is codex's and not released or closed"""
import os, sys, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import DIR, KINDS, read_item, now, opt


def main():
    args = sys.argv[1:]
    mine = opt(args, '--mine'); show_all = '--all' in args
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
            age = (today - datetime.date.fromisoformat(notes[0][0])).days
            rows.append((verb != 'ask', -age, kind, verb, holder or '-', who, f'{day} {hm}', age, title,
                         os.path.relpath(path, os.path.dirname(DIR)).replace(os.sep, '/')))
    rows.sort()
    for _, _, kind, verb, holder, who, last, age, title, rel in rows:
        print(f'{kind:8} {verb:8} held:{holder:6} last:{who:6} {last}  {age:2}d  {title}\n{"":10}{rel}')
    print(f'{len(rows)} item(s)')


if __name__ == '__main__':
    main()
