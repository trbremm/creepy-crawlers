import {create, step} from './metabolism.js'

const $ = id => document.getElementById(id)
const canvas = $('garden'), P = Pyro.kit(canvas.getContext('2d'))
const defaults = {seed:1,energy:1000,ask:120,miss:100,rent:1,wire:1,regular:100,burst:4,primitives:4}
const next = {...defaults}
let s, timer, start, inherited, trail, cursor, pods
const label = (v,x,y,size=23) => P.label(String(v),x,y,{size,align:'center',base:'middle'})
const signed = n => n>0 ? '+'+n : String(n)
const places = [0,1,2,3]
const lamp = i => [105+i*170,275]

window.addEventListener('davinci-redraw', () => draw());
function draw() {
  P.ground(720,514)
  const last = s.history.at(-1), active = $('shelf').value
  label('Spark '+s.cfg.seed,90,31)
  label(s.live.length+' possible rules',360,31,26)
  label('Step '+s.tick,628,31)
  pods = [...new Set([...(inherited||[]),...Object.keys(s.trees)])].map((rule,j,all)=>{
    const row = Math.floor(j/8), n = Math.min(8,all.length-row*8)
    return {rule,x:360+(j%8-(n-1)/2)*84,y:82+row*62}
  })
  for (const {rule,x,y} of pods) {
    if (!s.live.includes(rule)) continue
    for (const i of places) if (+rule[i] || active===rule)
      P.thread([x+14*i-21,y+6],lamp(i),{
        a:active===rule ? (+rule[i] ? .92 : .25) : .15,
        w:active===rule && +rule[i] ? 2.8 : 1,seed:x+i,sag:10
      })
  }
  for (const {rule,x,y} of pods) {
    if (!s.live.includes(rule)) {
      P.circle(x,y,34,{ry:17,a:.25})
      P.seg(x-24,y+12,x+24,y-12,{a:.3})
      continue
    }
    if (active===rule) P.circle(x,y,40,{ry:26,w:2})
    P.ball(x,y,35,{ry:20,seed:x,wash:Pyro.tint(active===rule?'moss':'ochre',.38)})
    for (const i of places) {
      const px=x+14*i-21
      P.circle(px,y,5)
      if (+rule[i]) P.knot(px,y,5)
    }
  }
  for (const i of places) {
    const [x,y]=lamp(i), here=last?.x===i
    const count=s.live.filter(r=>+r[i]).length
    if (here) {
      P.circle(x,y,54,{w:2})
      for (let j=0;j<10;j++) {
        const a=j*Math.PI/5
        P.seg(x+56*Math.cos(a),y+56*Math.sin(a),x+65*Math.cos(a),y+65*Math.sin(a))
      }
    }
    P.ball(x,y,46,{seed:i+7,wash:Pyro.tint(here?'ember':'sea',here ? .42 : .18)})
    label(s.live.length ? count+'/'+s.live.length : '?',x,y,29)
    label('place '+i,x,358)
  }
  P.thread([24,385],[696,385])
  label('reserve',96,418)
  label(s.energy,96,461,35)
  const recent=s.history.slice(-18)
  if (!recent.length) label('Step to follow the reserve',437,444,25)
  else {
    const peak=Math.max(1,...recent.map(e=>Math.abs(e.delta)))
    P.thread([189,439],[546,439])
    recent.forEach(({delta},i)=>{
      const x=202+19*i, y=439-42*delta/peak
      P.seg(x,439,x,y,{w:3})
      P.ball(x,y,6,{wash:Pyro.tint(delta<0?'ember':'moss',.6)})
    })
    label('this turn',626,418)
    label(signed(last.delta),626,461,31)
  }
}

function describe(e) {
  return [e.kind,e.x==null?null:'place '+e.x,e.source,
    e.guess==null ? null : 'predicted '+e.guess,
    e.answer==null ? null : 'saw '+e.answer,signed(e.delta),e.note].filter(Boolean).join(' · ')
}
function tree(t) {
  return Array.isArray(t) ? t[0]+'('+t.slice(1).map(tree).join(', ')+')' : String(t)
}
function inspect() {
  const r=$('shelf').value
  $('ancestry').textContent=r ? (s.trees[r]===undefined?'Inherited lookup':tree(s.trees[r]))+' → '+r+' → light at '+(places.filter(i=>+r[i]).join(', ')||'no places') : 'No rule left to inspect.'
  draw()
}
function render() {
  for (const k of ['ask','miss','rent','wire','regular']) {
    $(k).value=s.cfg[k]
    $(k).nextElementSibling.textContent=s.cfg[k]
  }
  const old=$('shelf').value
  $('shelf').replaceChildren(...s.live.map(r=>new Option(r,r)))
  if (s.live.includes(old)) $('shelf').value=old
  $('remove').disabled=$('forget').disabled=!s.live.length
  $('inherit').disabled=!s.saved.length
  $('legacy').textContent=s.saved.length+' rules available to pass on.'
  $('status').textContent=(!s.live.length ? 'The shelf has run out of explanations.' :
    s.pending && s.live.length>1 ? (s.suspended?'A question is on hold.':'A question awaits a budget check.') : 'No question waiting.')+
    ' Sealed guesses '+s.waiting.length+' / '+s.cfg.burst+'. Reserve '+s.energy+'.'
  $('costs').textContent='Starting reserve '+s.cfg.energy+' · visits +'+s.income+' · gifts +'+
    (trail.slice(0,cursor).filter(([k])=>k==='feed').length*200)+'\n'+
    Object.entries(s.costs).map(([k,v])=>k+' −'+v).join(' · ')
  $('suspended').textContent=s.suspended?'Resume asking':'Interrupt'
  $('exception').textContent=s.exception?'Restore place 3':'Flip place 3'
  $('table').textContent=s.table?'Use trees':'Use lookup'
  $('note').textContent=s.history.length ? describe(s.history.at(-1)) : 'Select a pod to see where its predictions go.'
  $('ledger').replaceChildren(...s.history.slice(-30).reverse().map(e=>{
    const li=document.createElement('li')
    li.textContent=describe(e)
    return li
  }))
  $('ledger').start=s.history.length
  $('back').disabled=!cursor
  $('replay').disabled=!trail.length
  inspect()
}

function act([key,v]) {
  if (key==='step') step(s)
  else if (key==='remove' || key==='forget') {
    s.live=s.live.filter(r=>key==='remove' && r!==v)
    s.saved=[...s.live]
    if (s.live.length<2) s.pending=false
  }
  else if (key==='feed') s.energy+=200
  else if (key in defaults) s.cfg[key]=v
  else s[key]=!s[key]
}
function change(key,v) {
  trail.length=cursor
  trail.push([key,v])
  act(trail[cursor++])
  render()
}
function stop() {
  clearInterval(timer)
  timer=null
  $('run').textContent='Run'
}
function rewind(to) {
  stop()
  s=create({...start},inherited?.slice()??null)
  cursor=0
  while(cursor<to) act(trail[cursor++])
  render()
}
function ignite(inherit=false) {
  start={...next}
  if (s) for (const k of ['ask','miss','rent','wire','regular']) start[k]=s.cfg[k]
  inherited=inherit?s.saved.slice():null
  trail=[]
  rewind(0)
}
function play(replay) {
  $('run').textContent='Pause'
  timer=setInterval(()=>{
    if (replay) {
      act(trail[cursor++])
      render()
      if (cursor===trail.length) stop()
    } else {
      const t=s.tick
      change('step')
      if (s.tick===t || s.energy<=0 || cursor>=256) stop()
    }
  },850)
}
for (const [section,dials] of Object.entries({
  prices:[['ask','Asking',300],['miss','Mistake',300],['rent','Memory',10],['wire','Communication',10],['regular','Regularity %',100]],
  initial:[['seed','Firing seed',999,1],['energy','Reserve',3000,0,10],['primitives','Starting pieces',4,2],['burst','Burst',16,1]]
})) for (const [id,name,max,min=0,stride=1] of dials) {
  const row=document.createElement('label')
  row.className='dial'
  row.textContent=name
  const input=document.createElement('input'), counter=document.createElement('b')
  Object.assign(input,{type:'range',min,max,step:stride,id,value:defaults[id]})
  counter.textContent=input.value
  input.oninput=()=>{
    stop()
    counter.textContent=input.value
    if (section==='initial') next[id]=+input.value
    else change(id,+input.value)
  }
  row.append(input,counter)
  $(section).append(row)
}
for (const key of ['step','remove','forget','table','suspended','exception','feed'])
  $(key).onclick=()=>{stop();change(key,$('shelf').value)}
$('run').onclick=()=>timer?stop():play(false)
$('back').onclick=()=>rewind(cursor-1)
$('reset').onclick=()=>{trail=[];rewind(0)}
$('replay').onclick=()=>{rewind(0);play(true)}
$('ignite').onclick=()=>ignite()
$('inherit').onclick=()=>ignite(true)
$('shelf').onchange=inspect
canvas.onclick=e=>{
  const box=canvas.getBoundingClientRect()
  const x=(e.clientX-box.left)*720/box.width, y=(e.clientY-box.top)*514/box.height
  const pod=pods.find(p=>Math.abs(p.x-x)<39&&Math.abs(p.y-y)<25&&s.live.includes(p.rule))
  if (pod) { stop(); $('shelf').value=pod.rule; inspect() }
}
ignite()
