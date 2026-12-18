"""Genesis #348. Replay a pinned Pandora pupil at the pen-to-reader boundary."""
from collections import Counter, defaultdict
from io import BytesIO
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from mendel import escher
from .cajal_school import digest
from .escher_school import node_env

PIN = "a1d132670714e2a6241559d2fdb9491c98658a2d"
FILES = ["pandora/escher_mosaic.mjs", "volumes/escher.mjs", "volumes/voice.mjs"]
SEEDS = (11, 29, 47)
SCRIPT = """
import net from 'node:net';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error('offline')};
const {round}=await import('./pandora/escher_mosaic.mjs');
const {develop}=await import('./volumes/escher.mjs');
const {penBoard,eyeBoard,ink,reader,frames,visible}=JSON.parse(readFileSync(0,'utf8'));
const pen=develop(penBoard,ink), cut=develop(penBoard,ink);
const eyes=Array.from({length:3},()=>develop(eyeBoard,reader));
const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const rows=frames.map((pixels,i)=>{
  const paper=round(pen,pixels,'bend'), raw=round(cut,pixels,'cut');
  if(hash(raw)!==hash(pixels))throw Error('cut failed');
  const a=eyes[0].look(paper), b=eyes[1].look(visible[i]), c=eyes[2].look(raw);
  if(hash(a)!==hash(b))throw Error('source changed response at '+i);
  return [paper,a.action,b.action,c.action,hash(a),hash(c),Number(hash(a.loads)!==hash(c.loads))];
});
for(const eye of eyes)if(hash(eye.save())!==hash(reader))throw Error('reader changed');
process.stdout.write(JSON.stringify(rows));
"""


def study():
    names = ['cases'] + [f'{s}-{k}' for s in SEEDS for k in ('memory', 'bend', 'results')]
    paths = FILES + [f'escher/mosaic/{name}.json' for name in names]
    archive = check_output(['git', 'archive', '--format=zip', PIN, '--', *paths])
    counts = defaultdict(Counter)
    result = dict(pin=PIN, voluntary_look=None, seeds={})
    with ZipFile(BytesIO(archive)) as files, TemporaryDirectory() as root:
        for path in FILES:
            files.extract(path, root)

        def read(name):
            return json.loads(files.read(f'escher/mosaic/{name}.json'))

        cases = read('cases')
        result['cases'] = digest(cases)
        cmd = ['node', '--permission', *['--allow-fs-read='+p for p in FILES],
               '--input-type=module', '-e', SCRIPT]
        for seed in SEEDS:
            pen, eye, saved = [read(f'{seed}-{k}') for k in ('bend', 'memory', 'results')]
            boards = [escher.grow(m['gene']) for m in (pen, eye)]
            for board, memory in zip(boards, (pen, eye)):
                assert escher.say_back(board) == memory['gene']
            # The replay retina gets only the archived sheet. No case IDs or grades.
            job = dict(penBoard=boards[0], eyeBoard=boards[1], ink=pen['ink'],
                       reader=eye['reader'], frames=[c['pixels'] for c in cases],
                       visible=[r['paper'] for r in saved['bend']])
            payload = json.dumps(job).encode()

            def run():
                return check_output(cmd, cwd=root, env=node_env(), input=payload)

            raw = run()
            assert raw == run()
            rows = json.loads(raw)
            for i, (case, row) in enumerate(zip(cases, rows, strict=True)):
                paper, a, b, c, _response, _cut, changed = row
                assert dict(paper=paper, guess=a) == saved['bend'][i]
                assert a == b and c == saved['raw'][i]['guess']
                if case['bend_overlap']:
                    continue
                truth = case['label']
                counts[case['detail']].update(
                    n=1, altered=int(paper != case['pixels']), exact=int(paper == case['frame']),
                    same=int(a == b), pen_correct=int(a == truth), visible_correct=int(b == truth),
                    raw_correct=int(c == truth), cut_load_change=changed,
                    gained=int(a == truth != c), lost=int(c == truth != a))
            result['seeds'][seed] = dict(genes=[digest(b['gene']) for b in boards],
                                        checkpoints=[digest(pen['ink']), digest(eye['reader'])],
                                        restart=digest(rows), rows=rows)
            print('replayed', seed, flush=True)
    assert counts['straight']['n'] == 552 and counts['corner']['n'] == 177
    result['counts'] = counts
    print(json.dumps(counts))
    return result


if __name__ == '__main__':
    data = study()
    Path('log/2026-12-18/imagination-348.json').write_text(
        json.dumps(data, separators=(',', ':')).replace('],[[', '],\n[[')+'\n', encoding='utf8')
