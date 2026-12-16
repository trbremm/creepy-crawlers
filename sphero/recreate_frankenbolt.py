"""Rebuild listening Frankenbolt from the released local kit and export a single-file toy."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT/'volumes/results/DrFrankenstein-builder-v2.zip'
PAGE = ROOT/'docs/frankenbolt/compiled.html'
BRAIN = ROOT/'sphero/results/frankenbolt.compiled.json'


def read(path):
    return path.read_text(encoding='utf-8-sig')


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one source marker {old}')
    return text.replace(old, new)


def browser_runtime(kit, board):
    # Use the same evaluator and organ constructors. Strip Node I/O and expose
    # read-only probes for the actual clock object and both motor latches.
    engine = read(kit/'volumes/engine.mjs')
    engine = engine[engine.index('const ops ='):engine.index('export function run(')]
    engine = engine.replace('export function ', 'function ')
    code = read(kit/'volumes/robot_live.mjs')
    code = code[code.index('function grow('):code.index('function verify(')]
    code = replace(code, 'function instantiate(payload)', 'function instantiate(payload, observe)')
    code = replace(code, 'function organ({part, params})', 'function organ({part, params}, observe)')
    code = replace(code, 'run:organ(g)', 'run:organ(g, observe)')
    code = replace(code, 'return ({beat}) => {', 'observe(brain); return ({beat}) => {')
    code = replace(code, 'const motor = createStepper(prepare(payload.program, []));', """
  const program = prepare(payload.program, []);
  for (const name of ['park','heading']) {
    const slot = payload.program.names.indexOf('root/'+name+'/reverse');
    assert.ok(slot >= 0, 'Missing display slot '+name);
    program.outputs.push(slot);
  }
  const motor = createStepper(program);""")
    code = replace(code, 'const [drive_mps]', 'const [drive_mps, parked, reverse]')
    code = replace(code, 'return {drive_mps, trace}', 'return {drive_mps, trace, parked, reverse}')
    return '\n'.join(['(() => {', "'use strict';", 'const board = '+board+';',
        'const K=Knocks, Tap=TapEar, weights=TapEarWeights;',
        'const assert={ok(test,msg){if(!test)throw Error(msg)}};', engine, code,
        read(ROOT/'sphero/compiled_twin.js'), '})();'])


def render(kit, board):
    docs = ROOT/'docs'
    original = read(docs/'frankenbolt/index.html')
    html = original[:original.index('<script src=')]
    html = ''.join(line for line in html.splitlines(keepends=True) if 'class="compiled-link"' not in line)
    html = replace(html, '<link rel="stylesheet" href="../style/pyro.css">',
                   '<style>'+read(docs/'style/pyro.css')+'</style>')
    html = html.replace('A growing clock','The listening clock').replace('BOLT simulation','Compiled twin')
    html += """<script>if(location.protocol==='file:' && !location.pathname.includes('/docs/frankenbolt/'))
document.querySelector('.cc-home').href='#stage';</script>"""
    html = replace(html, '<p><a href="ear.html">Grow an ear from incomplete words →</a></p>', """
<small>Four knocks · one missing</small>
<h2>Talk to Frankenbolt</h2>
<div class="row"><button data-word="stop">Stop</button><button data-word="here">Here</button>
<button data-word="again">Again</button><button data-word="me">Me</button></div>
<p><strong id="heard" aria-live="polite"></strong></p>
<p>Send <b>Stop</b> and change the beacon to 12. Watch the loop grow while the ball rests.
Send <b>Here</b> to release the brake. <b>Again</b> and <b>Me</b> leave it alone.</p>
<article></article>""")
    html = html.replace('Frankenbolt pushes when','With the brake off, Frankenbolt pushes when')
    html = replace(html, '<p><a href="../volume/genome.html">Grow a clock from scratch</a></p>',
        '<p>A hollow circle marks a blocked push. The score counts predictions even while parked. '
        'Each button sends the first four knocks of a five-knock phrase. The ear grew from incomplete examples. '
        'A paused command advances one tick. Replay clears the two memory bits.</p>'
        '<p>DrFrankenstein v2 · listening genome · '+json.loads(board)['sha256'][:12]+'</p>')
    # Exclude the reference World entirely. Only its shared ring and beacon are used.
    live = read(kit/'docs/frankenbolt/live.js')
    live = live[:live.index('  class World ')] + live[live.index('  class Lamp '):]
    live = replace(live,'Ring,Brain,World,Lamp','Ring,Brain,Lamp')
    sources = [read(docs/'style/hyper-slice.js'), read(docs/'style/hyper-bench.js'),
               read(docs/'style/pyro.js'), read(kit/'docs/frankenbolt/parts.js'), live,
               read(kit/'docs/frankenbolt/listening.js'), read(kit/'docs/bolt/tapear.js'),
               read(kit/'docs/bolt/tapear-weights.js'), browser_runtime(kit,board),
               read(docs/'frankenbolt/view.js')]
    def inline(source, attrs=''):
        # Usage examples in both shared scripts contain literal closing tags.
        return '<script'+attrs+'>\n'+source.replace('</script',r'<\/script')+'\n</script>\n'
    for source in sources:
        html += inline(source)
    return html+inline(read(docs/'style/pin.js'),' data-pin="#stage"')+'</body></html>'


def main():
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != '1052deabafea6abf7b8e2af9cabe23714cfb61d3457af0be2d0b8253440cf636':
        raise ValueError('Expected the verified DrFrankenstein builder v2 archive')
    with tempfile.TemporaryDirectory() as temp:
        with ZipFile(KIT) as z:
            z.extractall(temp)
        kit = Path(temp)/'DrFrankenstein'
        brain = kit/'Frankenbolt.json'
        subprocess.run([sys.executable,'-E','-S','-B','-m','volumes','make','listening',
                        '--out',brain.name],cwd=kit,check=True)
        if read(brain) != read(kit/'brains/listening.json'):
            raise ValueError('Rebuild differs from kit reference')
        subprocess.run(['node','sphero/check_robot_live.mjs',str(brain)],cwd=ROOT,check=True)
        html = render(kit,read(brain))
        BRAIN.write_bytes(brain.read_bytes())
        PAGE.write_text(html,encoding='utf-8',newline='\n')


if __name__ == '__main__':
    main()
