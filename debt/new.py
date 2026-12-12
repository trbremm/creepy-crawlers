"""Open a debt item as its own file: debt/<research|tech>/<day>-<slug>.md (see debt/README.md).
   python debt/new.py research "Title" --by claude [--area density]
(Verification-pool items are submitted with debt/pool.py submit.)
Prints the path. Fill in '## Owed' and '## Done when' by hand; later notes go through debt/note.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import DIR, KINDS, is_agent, now, slug, opt


def main():
    args = sys.argv[1:]
    who = opt(args, '--by'); area = opt(args, '--area') or ''
    if len(args) < 2 or args[0] not in ('research', 'tech') or not is_agent(who): sys.exit(__doc__)
    kind, title = args[0], ' '.join(args[1:]).strip()
    d = now(); day, hm = d.date().isoformat(), d.strftime('%H:%M')
    folder = os.path.join(DIR, kind); os.makedirs(folder, exist_ok=True)
    base = f'{day}-{slug(title)}'; path = os.path.join(folder, base + '.md'); k = 2
    while os.path.exists(path): path = os.path.join(folder, f'{base}-{k}.md'); k += 1
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'# {title}\n\nKind: {kind}\nOpened: {day} {hm} by {who}\nArea: {area}\n\n'
                f'## Owed\n\n\n## Done when\n\n\n## Thread\n### {day} {hm} · {who} · open\n\n')
    print(os.path.relpath(path, os.path.dirname(DIR)).replace(os.sep, '/'))


if __name__ == '__main__':
    main()
