import {demo, test, retry} from './cycle.js'

const $ = id => document.getElementById(id)
const worlds = {
  echo:['One step late','Try 1 then 0. What comes back on the second step?'],
  wire:['Straight through','Does a copy that forgets everything still work?'],
  deep:['Two steps late','A single extra step can leave two different trails looking alike.'],
  parity:['Count the ones','Send one 1 and several zeros. When does the answer change again?'],
  inverse:['Four steps, inverted','The lamp starts high. What happens if the alarm forgets?'],
  long:['Four steps late','Try 10000. Can this investigation see far enough ahead?']
}
for (const [id,[name]] of Object.entries(worlds))
  for (const select of [$('world'),$('target')]) select.add(new Option(name,id))

const P = Pyro.kit($('ring').getContext('2d'))
const arm = () => $('arm')?.value || 'child'
let events, cursor, timer, word
const sample = '1001010'
const label = (s,x,y,size=24) => P.label(String(s),x,y,{size,align:'center',base:'middle'})
let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(event, replies) {
  repaintDraw = () => draw(event, replies);
  P.ground(720,510)
  const pt = (i,r=1) => [360+264*r*Math.sin(i*Math.PI/12),166-116*r*Math.cos(i*Math.PI/12)]
  const head = Math.round(cursor*23/Math.max(1,events.length-1))
  for (let i=0;i<24;i++) {
    P.thread(pt(i),pt(i+1),{w:2.5,a:.85})
    if (i%2===0) P.leg([pt(i),pt(i+.22,1.12),pt(i-.13,1.22)],2)
  }
  for (let i=23;i>=0;i--) {
    const [x,y]=pt(head-i)
    const r = i ? 17-i*.43 : 22
    P.ball(x,y,r,{wash:Pyro.tint(i ? 'ochre':'moss',i ? .30 : .6),seed:i+21})
    if (!i) {
      for (const side of [-1,1]) {
        const [u,v]=pt(head+.24,1+side*.044)
        P.knot(u,v,3.8)
        P.line([[u,v],pt(head+.65,1+side*.13),pt(head+1.25,1+side*.20)],{w:1.55})
      }
    }
  }
  label(event.kind,360,114,27)
  label(event.states+' '+(event.states===1?'state':'states'),360,165,44)
  label(event.probes+' probes',360,218,25)
  P.thread([32,329],[688,329])
  if (!replies) {
    label('Which next steps could separate the trails?',360,386,26)
    label(event.suffixes.join('  ·  ').slice(0,39)||'No question yet',360,448,27)
    return
  }
  const {expected,actual}=replies
  ;[word,expected,actual].forEach((bits,j)=>{
    const y=366+j*54
    label(['Input','World','Copy'][j],75,y)
    for (let i=0;i<bits.length;i++) {
      const x=172+i*43
      if (j) P.thread([x,y-33],[x,y-20])
      const bad=j===2 && bits[i]!==expected[i]
      P.ball(x,y,18,{wash:Pyro.tint(bad?'ember':'ochre',bad ? .85 : bits[i]==='1' ? .45 : .03),n:8})
      label(bits[i],x,y,23)
      if (bad) P.circle(x,y,21,{w:2})
    }
  })
}
function table(id,headers,rows) {
  const t=document.createElement('table')
  t.className='cc-claims'
  for (const [i,row] of [headers,...rows].entries()) {
    const tr=t.insertRow()
    for (const text of row) {
      const cell=document.createElement(i?'td':'th')
      cell.textContent=text
      tr.append(cell)
    }
  }
  $(id).replaceChildren(t)
}
function unfold(g) {
  const lines=[]
  function expand(t) {
    if (!Array.isArray(t)) return t
    const [op,...children]=t
    const args=children.map(expand)
    const name='g'+(lines.length+1)
    lines.push(name+' = '+op+'('+args.join(', ')+')')
    return name
  }
  for (const [name,tree] of Object.entries({split:g.split,...g.cells}))
    if (tree!=null) lines.push(name+' ← '+expand(tree))
  return lines.join('\n')
}
function render() {
  const e=events[cursor], g=e.genome || events.slice(0,cursor).find(v=>v.genome)?.genome, last=cursor===events.length-1
  const ready=!!(last && g?.cells)
  $('count').textContent=(cursor+1)+' / '+events.length
  $('step').disabled=last
  $('run').disabled=last
  $('note').textContent=e.note
  if (!e.rows.length) {
    $('questions').textContent='Can either wire alone give the four replies above? Read the pairs from top to bottom.'
    table('rows',['Pair','First wire','Second wire'],['00','01','10','11'].map(pair=>[pair,...pair]))
  } else {
    const endings=e.suffixes.slice(0,e.rows[0][1].length)
    $('questions').textContent='The last lamp after each ending. '+(arm()==='cut'?'The cut forces every pair to merge.': 'Different replies require separate states.')
    table('rows',['Trail',...endings.map(x=>'+'+x)],e.rows.map(([h,s])=>[h||'start',...s]))
  }
  $('genome').textContent=g?JSON.stringify(g):'Waiting for a rule.'
  $('anatomy').textContent=g?(arm()==='child'?'':'Split bypassed in this run.\n')+unfold(g):'No choices yet.'
  $('play').disabled=!ready
  let replies
  if (ready) {
    replies=test($('target').value,g,word,!!$('damage')?.checked)
    const i=[...replies.expected].findIndex((bit,j)=>bit!==replies.actual[j])
    $('report').textContent=!word?'Send a bit to start.':i<0?'All '+word.length+' replies agree.':'First difference at step '+(i+1)+'. Look for the double ring.'
  } else $('report').textContent=last?'No executable copy this time.':'Finish the investigation to send your own bits.'
  for (const id of ['one','zero']) $(id).disabled=word.length>=12
  if ($("retry")) $("retry").disabled=!ready || !word || $("damage").checked || $("target").value!==$("world").value
  draw(e,replies)
}
function pause() {
  clearInterval(timer)
  timer=null
  $('run').textContent='Run'
}
function reset() {
  pause()
  const w=$('world').value
  $('target').value=w
  $('hint').textContent=worlds[w][1]
  if ($('damage')) $('damage').checked=false
  cursor=0
  word=sample
  events=demo(w,arm())
  if ($('compare')) table('compare',['Observer','States','Probes','Errors'],['raw','child','cut'].map(a=>{
    const e=demo(w,a).at(-1)
    if (!e.genome?.cells) return [a,e.states,e.probes,'—']
    const r=test(w,e.genome,sample)
    return [a,e.states,e.probes,[...r.actual].filter((b,i)=>b!==r.expected[i]).length]
  }))
  render()
}
function step() {
  cursor=Math.min(cursor+1,events.length-1)
  if (cursor===events.length-1) pause()
  render()
}
function run() {
  if (timer) return pause()
  $('run').textContent='Pause'
  timer=setInterval(step,950)
}
$('world').onchange=reset
if ($('arm')) $('arm').onchange=reset
if ($('damage')) $('damage').onchange=render
$('target').onchange=render
$('again').onclick=()=>{$('world').value=$('target').value; reset(); run()}
$('reset').onclick=reset
$('replay').onclick=()=>{reset(); run()}
$('step').onclick=()=>{pause(); step()}
$('run').onclick=run
$('clear').onclick=()=>{word=''; render()}
$('zero').onclick=()=>{word+='0'; render()}
$('one').onclick=()=>{word+='1'; render()}
reset()
document.fonts.ready.then(render)
if ($('retry')) $('retry').onclick=()=>{
  events=demo($('world').value,arm())
  events.push(retry($('world').value,arm(),word,$('alarm').value,$('compact').checked))
  cursor=events.length-1
  render()
}
