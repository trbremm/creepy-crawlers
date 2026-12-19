"""Audit #583 against local public Git objects. Never run candidate source."""
import itertools
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from pandora import roam

BASE = 'e8d821d68f25eaf0966e92bfdb2f7a5fc7bc1b9c'
FILES = ('volumes/curious.mjs', 'docs/frankenbolt/tissue.mjs', 'pandora/curious.mjs')


def git(*args):
    return subprocess.check_output(['git', *args])


def variants():
    sources = {path: {} for path in FILES}
    history = git('log', '--remotes=origin', BASE, '--full-history', '-m',
                  '--no-renames', '--raw', '--no-abbrev', '--format=%H', '--', *FILES)
    for line in history.decode().splitlines():
        if line.startswith(':'):
            _, _, _, blob, action, path = line.split()
            if action != 'D':
                sources[path][blob] = revision
        elif line:
            revision = line
    for path, blobs in sources.items():
        choices = {}
        for blob, revision in sorted(blobs.items()):
            raw = git('cat-file', 'blob', blob)
            lf = raw.replace(b'\r\n', b'\n')
            for name, data in [('LF', lf), ('CRLF', lf.replace(b'\n', b'\r\n')), ('raw', raw)]:
                choices.setdefault(data, (blob, name))
            print(path, blob, 'at', revision)
        if not choices:
            raise RuntimeError(path)
        yield choices


def audit(root):
    board = json.loads(git('show', BASE + ':frankenbolt-roam/board.json'))
    origin = json.loads(git('show', BASE + ':frankenbolt-roam/origin.json'))
    checksum = origin.pop('checksum')
    if roam.digest(origin) != checksum or 'memory' in board:
        raise ValueError('wrong fixture or damaged envelope')
    target = origin['brain']
    print('origin', target)
    options = list(variants())
    paths = [root / name for name in FILES]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
    state = dict(time=None, light=None, familiar=[0]*len(board['bonds']),
                 bend=[0]*len(board['bonds']), activity=[0]*board['part']['weights']['n'])
    fixture = root / 'synthetic.json'
    hits = 0
    for count, values in enumerate(itertools.product(*options), 1):
        for path, data in zip(paths, values):
            path.write_bytes(data)
        signature = roam.signature(board)
        print([choices[value] for choices, value in zip(options, values)], signature)
        hits += signature == target
        if count == 1:
            control = roam.write_state(fixture, board, state, 'synthetic')
            if roam.read_state(fixture, board) != control:
                raise RuntimeError('round trip failed')
            paths[0].write_bytes(values[0] + b' ')
            try:
                roam.read_state(fixture, board)
            except ValueError as exc:
                if str(exc) != 'incompatible memory':
                    raise
            else:
                raise RuntimeError('changed bytes passed')
            print('synthetic accepted, one extra space rejected')
    print(count, 'candidates,', hits, 'matches')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder, patch.object(roam, 'ROOT', Path(folder)):
        audit(Path(folder))
