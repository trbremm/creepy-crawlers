"""Build a self-contained offline copy from the reviewed site and MuJoCo runtime."""
from pathlib import Path
import base64,gzip,html,json,re,sys

docs=Path('docs').resolve()
toy=docs/'kraken'
def read(p):return p.read_text(encoding='utf8')
def encode(b):return base64.b64encode(b).decode('ascii')
routes={}
def module(path):
    path=path.resolve()
    name='garden/'+path.relative_to(docs).as_posix()
    if name not in routes:
        routes[name]=''
        code=read(path)
        code=re.sub(r"(?m)^(import .*? from )'([.][^']+)'",lambda m:m[1]+"'"+module(path.parent/m[2])+"'",code)
        if path.name=='habitat.mjs':
            old="load(),fetch('./lagoon-birth.json').then(r=>r.json())"
            assert old in code
            code=code.replace(old,"load({wasmBinary:await window.wasmBytes,locateFile:p=>p}),window.gardenBirth")
        routes[name]='data:text/javascript;base64,'+encode(code.encode())
    return name

page=read(toy/'garden.html')
css=re.sub(r'@import [^;]*?\);','',read(docs/'style/site.css'))
css='\n'.join(line for line in css.splitlines() if not line.startswith('@import'))
page=page.replace('<link rel="stylesheet" href="../style/site.css">','<style>'+css+'</style>')
page=page.replace('<script src="../style/site.js" defer></script>','')
for name in ['pyro','pin']:
    attr=' data-pin="#board"' if name=='pin' else ''
    script=read(docs/('style/'+name+'.js')).replace('</script>',r'<\/script>')
    page=page.replace('<script src="../style/'+name+'.js"'+attr+'></script>',
                      '<script'+attr+'>'+script+'</script>')
main=module(toy/'habitat.mjs')
data=encode(gzip.compress((docs/'tentacle/mujoco.wasm').read_bytes(),mtime=0))
boot='<script type="importmap">'+json.dumps({'imports':routes})+'</script>'
boot+='<script>window.gardenBirth='+read(toy/'lagoon-birth.json')+';window.wasmBytes=new Response(new Blob([Uint8Array.from(atob("'+data+'"),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer().then(b=>new Uint8Array(b));</script>'
page=page.replace('<script type="module" src="habitat.mjs"></script>',boot+'<script type="module">import "'+main+'";</script>')
page=page.replace('<a href="index.html">Earlier Kraken experiments</a>','<details><summary>Credits and licenses</summary><pre style="white-space:pre-wrap">'+html.escape(read(docs/'tentacle/NOTICE.md')+'\n'+read(Path('LICENSE')))+'</pre></details>')
assert 'window.Pyro = api' in page and 'window.gardenBirth=' in page
Path(sys.argv[1]).write_text('\n'.join(line.rstrip() for line in page.split('\n')),encoding='utf8')
