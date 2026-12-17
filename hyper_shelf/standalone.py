"""Build local material editions without changing archived experiments."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGES = {}
LOCAL = ROOT / "spawn/local"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def replace(page, before, after):
    if page.count(before) != 1:
        raise ValueError(f"Expected one {before!r}, found {page.count(before)}")
    return page.replace(before, after)


def mount(page, anchor, title, tip, receiver=None):
    panel = f'<div data-material="{title}">{tip}</div>'
    scripts = ['hyper-slice', 'hyper-bench']
    if receiver:
        panel += f'<div data-receiver="{receiver}"></div>'
        scripts.append('hyper-receiver')
    else:
        panel += '<label><input id="returnBend" type="checkbox" checked> Feed bend back into the next step</label>'
    panel += ''.join(f'<script src="../style/{s}.js"></script>' for s in scripts)
    if not receiver:
        panel += """<script>
function materialGain() {return document.getElementById('returnBend').checked ? 1 : 0}
</script>"""
    return replace(page, anchor, anchor + '\n' + panel + '\n')


def save(name, page):
    if '../style/site.js' not in page:
        shell = '<link rel="stylesheet" href="../style/site.css">\n<script src="../style/site.js" defer></script>\n'
        page = page.replace('</head>', shell+'</head>', 1) if '</head>' in page else shell+page
    nav = '<a href="../journal/index.html#material-4" style="display:inline-block;margin:10px;color:inherit">Material toys</a>'
    body = re.search(r'<body[^>]*>', page)
    if body:
        page = replace(page, body[0], body[0] + nav)
    else:
        page = page.replace('</style>', '</style><body>' + nav, 1)
    pin = {'rings':'#cv','arms':'#cave','join':'canvas','context':'#grid'}.get(name)
    if pin:
        script = f'<script src="../style/pin.js" data-pin="{pin}"></script>'
        page = replace(page, '</html>', script+'</html>') if '</html>' in page else page+script
    PAGES[f"material-local/{name}.html"] = page


def bundle(folder):
    # Local scripts are classic scripts. Preserve their order and separate scopes.
    page = read(folder/'index.html')
    if folder.name.startswith('energy-dial'):
        page = page.replace('<script defer src="docs/style/site.js"></script>', '')
        for css in ['docs/ouroboros/bench.css', 'docs/style/site.css']:
            page = replace(page, f'<link rel="stylesheet" href="{css}">',
                           '<style>'+read(folder/css)+'</style>')
    def embed(match):
        src = match[1]
        if 'style/' in src:
            return match[0]
        return '<script>\n'+read(folder/src)+'\n</script>'
    page = re.sub(r'<script src="([^"]+)"></script>', embed, page)
    page = re.sub(r'(?:\.\./)*docs/', '../', page)
    page = re.sub(r'(?: · )?<a href="(?:README.md|summary.csv)">.*?</a>(?: · )?', '', page)
    return page


def live():
    page = read(ROOT/'rings/index.html')
    page = re.sub(r'^<link .*fonts\.google.*$', '', page, flags=re.M)
    page = mount(page, '<div class="side">', 'Two yielding contours',
                 'Bump the door. Each contour resists its recent radial steps.')
    page = replace(page, 'this.off[i] += st[i];',
                   'this.off[i] += st[i] - .2*materialGain()*drag[i];')
    line = next(l for l in page.splitlines() if 'materialGain()*drag' in l)
    page = replace(page, line, '    const drag=HyperBench.bank(this,st.map(v=>Math.tanh(v/2)));\n'+line)
    save('rings', page)

    page = mount(bundle(LOCAL/'mothlight'), '<div class="panel">', 'Paddle resistance',
                 'Watch a rally. A long stroke builds drag on the moving paddle.')
    page = replace(page, 'this.y=clamp(this.y+this.v/120,HALF,HEIGHT-HALF)',
                   '''const drag=Math.abs(HyperBench.point(this,this.v/355))
  this.y=clamp(this.y+this.v*(1-materialGain()*drag)/120,HALF,HEIGHT-HALF)''')
    save('mothlight', page)

    page = mount(bundle(LOCAL/'moving-observer'), '<aside>', 'Five flexible receptors',
                 'Step along the strip. Each receptor carries some of its recent contrast.')
    page = replace(page, 'moment=0,center=0', '''moment=0,center=0
  const bend=HyperBench.sites(s,u.map(v=>Math.tanh(4*scale*v)),
    ()=>Array.from({length:5},(_,i)=>({x:.4*(i-2),y:0,z:0})))''')
    page = replace(page, 'const x=u[i]*w[i]', 'const x=(u[i]+materialGain()*bend[i])*w[i]')
    save('observer', page)

    for name, sub, parent in [('tape','',''), ('carry','carry','tape'), ('growth','carry/growth','carry')]:
        page = mount(bundle(LOCAL/'plastic-turing'/sub), '<aside>', 'A yielding read head',
                     'Step across a run of equal symbols. The three contacts travel with the head.')
        page = replace(page, 'const a=this.head.act(this.cells[this.pos],r,noise)',
                       '''const rails=this.cells[this.pos]
  const imprint=HyperBench.bank(this,rails)
  const a=this.head.act(rails.map((v,i)=>v+materialGain()*imprint[i]),r,noise)''')
        if parent:
            page = page.replace('href="../index.html"', f'href="{parent}.html"')
        save(name, page)


def arms():
    # This archive still exposes all four games. Reuse the site's matching assets.
    page = mount(read(ROOT/'walk/tentacle_toy/touch_page.html'), '<div class="dash">',
                 'Yielding hinges', 'Fast bends build resistance. Try all four games. Archived scores predate this change.')
    for asset in ['mujoco.js','tent.json','feel.json','contact.json']:
        page = replace(page, "'"+('./' if asset.endswith('.js') else '')+asset+"'",
                       "'../tentacle/"+asset+"'")
    page = replace(page, '<script type="module">', '''<script type="module">
// Apply drag once per control interval. Free objects keep their own dynamics.
const hinges = new WeakMap()
function resist(m,d){
  let joints=hinges.get(d)
  if(!joints){
    joints=[]
    for(let i=0;i<m.njnt;i++){
      if(m.jnt_type[i]===3) joints.push({index:m.jnt_dofadr[i]})
    }
    hinges.set(d,joints)
  }
  const gain=materialGain(), velocity=d.qvel
  for(const joint of joints){
    const i=joint.index, bend=HyperBench.point(joint,Math.tanh(velocity[i]/3))
    velocity[i]*=1-gain*Math.abs(bend)
  }
}
''')
    page = page.replace("if (ROOT === 'fixed') for (let i = 0; i < TICK;",
                        "resist(m,d); if (ROOT === 'fixed') for (let i = 0; i < TICK;")
    page = page.replace('    for (let i = 0; i < TICK; i++) mj.mj_step(m, d);',
                        '    resist(m,d); for (let i = 0; i < TICK; i++) mj.mj_step(m, d);')
    page = page.replace('W.down = down2; for (let i = 0; i < TICK;',
                        'W.down = down2; resist(m,d); for (let i = 0; i < TICK;')
    page = replace(page, 'for (let s = 0; s < SUB; s++)', 'resist(m,d); for (let s = 0; s < SUB; s++)')
    assert page.count('resist(m,d);') == 6
    save('arms', page)


def receivers():
    for version in ('001','002'):
        page = mount(bundle(LOCAL/('energy-dial-'+version)), '<aside class="cc-side">',
                     'Two four-bit patterns', 'Step a round, then load both patterns.',
                     'Left then right. A zero bends down and a one bends up.')
        line = 'const last=trail.at(-1), [a,b]=last?.pair??scene(0)'
        page = replace(page, line, line+'''
  HyperReceiver.sample(()=>[...a,...b].map(x=>2*Number(x)-1),
    ()=>Array.from({length:8},(_,i)=>({x:.4*(i%4),y:i<4?0:1,z:0})))''')
        save('dial-'+version, page)

    for path in (ROOT/'biped/results').glob('toddler_*.html'):
        page = read(path)
        page = mount(page, re.search(r'<input [^>]*type="range"[^>]*>', page)[0],
                     'Four support pads', 'Move the time slider to change the pressure.',
                     'Right and left palms, then right and left knees. Half body weight fills one pad.')
        line = 'const [p,gap,loads,extra]=runs[choice.selectedIndex][+t.value]'
        page = replace(page, line, line+'''
 HyperReceiver.sample(()=>loads.map(v=>v/50),
   ()=>loads.map((_,i)=>({x:.5*(i%2),y:i<2?0:.8,z:0})))''')
        page = replace(page, '</style>', '''select,button{max-width:100%}
canvas{position:sticky;top:0;background:#101d27;z-index:1;max-height:52vh;object-fit:contain}
</style>''')
        save(path.stem, page)

    page = mount(read(ROOT/'agent_shelf/join.html'), '</footer>', 'Sixteen contacts',
                 'Change the wire and load again.', 'Receiver values divided by the common plot maximum.')
    line = "plot('Sender',row.h,53);plot('Receiver',recv,156);"
    page = replace(page, line, line+'\n HyperReceiver.sample(()=>recv.map(v=>v*scale/38));')
    save('join', page)

    page = mount(read(ROOT/'agent_shelf/information/Context.html'), '</footer>', 'Eight predictions',
                 'Reverse the example order and load again.', 'Signed log odds for rows 000 through 111, compressed with tanh.')
    page = replace(page, 'd.z.forEach((v,j)=>', 'HyperReceiver.sample(()=>d.z.map(Math.tanh));\n d.z.forEach((v,j)=>')
    save('context', page)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(ROOT))
    from pandora.ship import write_pages, ship
    if "--recapture-archives" not in sys.argv:
        ship()
        sys.exit(0)
    live()
    arms()
    receivers()
    write_pages(PAGES)
