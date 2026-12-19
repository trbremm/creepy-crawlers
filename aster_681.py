"""Run from the repo root with Python 3.13 and Node 22.17.1. No hardware."""
from fnmatch import fnmatchcase
import os
import sys
import tempfile
import zipfile
import hashlib
import json
from pathlib import Path
import subprocess

PIN = "dc396787f83ab90b02fbd6c7972618ea130b92671257817e952426a1d7f3adec"
FIRST = "c306b12586d196860cd5c3a5956be8cbfc4802d7"
BASE = "4ab0f71b05e82c61f5544d059f97d1c46c046135"
WORKER = 'pandora/seam_births.py'
TOKENS = [('pandora/aster.py', ',"spark"'), (WORKER, ",'yang'")]


def fingerprint(dest):
    names = ['mendel/aster.py', 'pandora/aster.py', 'pandora/aster_twin.mjs',
             'pandora/rings.mjs', WORKER, 'docs/frankenbolt/tissue.mjs',
             'docs/memory/engine.js', 'docs/sphero/twin.mjs']
    names += ['volumes/' + key + '.mjs' for key in
              ('aster', 'hypercloud', 'effort', 'critical_stream', 'resistance', 'seams', 'curious')]
    sources = {p: (dest/p).read_text(encoding='utf-8-sig') for p in names}

    def show(label, replacements):
        files = list((sources | replacements).values())
        value = hashlib.sha256(json.dumps(files).encode()).hexdigest()
        print(label, value, flush=True)
        return value

    for mask in range(4):
        edits = {p: sources[p].replace(token, '') for i, (p, token) in enumerate(TOKENS)
                 if mask & (1 << i)}
        value = show('removed ' + str(sorted(edits)), edits)
    if value != PIN:
        raise ValueError('Two dispatch removals did not recover the archive')
    for rev in ('22ee19ba7', 'b5cd6e249', '9936b958a', BASE):
        data = subprocess.check_output(['git', 'show', rev + ':' + WORKER])
        show(rev, {WORKER: data.decode('utf-8-sig').replace('\r\n', '\n')})

FILES = [
    'pandora/*.py', 'pandora/*.mjs', 'mendel/*.py', 'volumes/*.mjs',
    'volumes/*.py', 'sphero/*.py', 'volumes/t1_geometry.json',
    'docs/fly/*.js', 'docs/memory/parts.js', 'docs/recursive-hive/*.js',
    'docs/pillbug/*.mjs', 'docs/sphero/*.mjs', 'docs/bolt/*.js',
    'docs/frankenbolt/tissue.mjs', 'docs/memory/engine.js',
    'frankenbolt-effort/run-*/window-01.jsonl', 'frankenbolt-aster',
    'frankenbolt-aster-*/request.json', 'genome/*.json',
]


def extract(rev, dest):
    archive = dest / 'sim.zip'
    names = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', rev]).decode().splitlines()
    files = [p for p in FILES if p == 'frankenbolt-aster' or any(fnmatchcase(n, p) for n in names)]
    subprocess.run(['git', 'archive', '--format=zip', '-o', str(archive), rev, '--',
                    *files], check=True)
    with zipfile.ZipFile(archive) as source:
        source.extractall(dest)


def reconstruct(dest):
    for name, token in TOKENS:
        path = dest / name
        raw = path.read_bytes()
        if raw.count(token.encode()) != 1:
            raise ValueError(name)
        path.write_bytes(raw.replace(token.encode(), b''))


RUN = """
from pandora import aster
import sys

request = aster.receipt(aster.GOAL)
print('runtime source', request['source'], flush=True)
if sys.argv[1] == 'pin' and request != aster.load(aster.ROOT/'frankenbolt-aster/request.json'):
    raise ValueError('Reconstruction failed before growth')
aster.grow(aster.GOAL, 'fresh')
"""


def compare(dest):
    archive = dest / 'frankenbolt-aster'
    fresh = dest / 'fresh'
    diffs = {}
    expected = {'request.json', 'genome.json', 'development.json', 'replay.json', 'results.json', 'trials.json'}
    for folder in (archive, fresh):
        if {p.name for p in folder.glob('*.json')} != expected:
            raise ValueError(f'Unexpected file set in {folder}')
    for path in sorted(archive.glob('*.json')):
        old = json.loads(path.read_bytes())
        new = json.loads((fresh/path.name).read_bytes())
        if old != new:
            if isinstance(old, dict) and isinstance(new, dict):
                diffs[path.name] = sorted(k for k in old.keys() | new.keys()
                                          if k not in old or k not in new or old[k] != new[k])
            else:
                diffs[path.name] = 'changed'
        print(path.name, hashlib.sha256(json.dumps(new, sort_keys=True).encode()).hexdigest())
    print('differences', diffs)
    return diffs


def main():
    os.environ.update(GIT_NO_LAZY_FETCH='1', GIT_NO_REPLACE_OBJECTS='1')
    unexpected = []
    for label, rev in [('pin', FIRST), ('first', FIRST), ('current', BASE)]:
        dest = Path(tempfile.mkdtemp(prefix='aster681-'))
        print(label, rev, dest, flush=True)
        extract(rev, dest)
        if label == 'pin':
            fingerprint(dest)
            reconstruct(dest)
        if label == 'current':
            for p in sorted(dest.glob('frankenbolt-aster-*/request.json')):
                print(p.parent.name, json.loads(p.read_bytes())['parent'])
        subprocess.run([sys.executable, "-B", "-c", RUN, label], cwd=dest, check=True)
        expected = {} if label == 'pin' else {'request.json': ['source']}
        if compare(dest) != expected:
            unexpected.append(label)
    if unexpected:
        raise SystemExit('Inspect preserved outputs for ' + str(unexpected))


if __name__ == '__main__':
    main()
