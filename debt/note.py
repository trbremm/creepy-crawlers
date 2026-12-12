"""Append a note to a debt item (see debt/README.md). The verb of the last note is the item's status.
   python debt/note.py debt/tech/<file>.md <open|ask|claim|answer|release|close|reopen> --by <claude|codex|owner> "text"
Never edit above '## Thread' or another agent's note; add a note instead."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import VERBS, WHO, now, opt


def main():
    args = sys.argv[1:]
    who = opt(args, '--by')
    if len(args) < 3 or args[1] not in VERBS or who not in WHO or not os.path.isfile(args[0]): sys.exit(__doc__)
    path, verb, text = args[0], args[1], ' '.join(args[2:]).strip()
    with open(path, encoding='utf-8') as f: body = f.read()
    if '\n## Thread' not in body: sys.exit(f'{path}: no "## Thread" section')
    d = now()
    sep = '' if body.endswith('\n\n') else ('\n' if body.endswith('\n') else '\n\n')
    with open(path, 'a', encoding='utf-8', newline='\n') as f:
        f.write(f'{sep}### {d.date().isoformat()} {d.strftime("%H:%M")} · {who} · {verb}\n{text}\n')
    print(f'{path}: {verb}')


if __name__ == '__main__':
    main()
