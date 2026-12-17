import {pair,instrument,retry} from './eye.js'
import {examine,explain,question} from './mind.js'
const $=id=>document.getElementById(id)
const probes=pair.map(b=>instrument(b,'grey',true)), reports=probes.map(examine)
const P=Pyro.kit($('ring').getContext('2d'))
const label=(s,x,y,size=23)=>P.label(String(s),x,y,{size,align:'center',base:'middle'})
const thread=(a,b)=>P.thread(a,b,{w:2,a:.85})
function bead(x,y,v,r=13){
  P.ball(x,y,r,{wash:Pyro.tint(v?'ochre':'moss',v?.62:.06),seed:x+y,n:10})
  if(v) P.circle(x,y,r+4,{w:2.5})
}
let word='111100',t=2,timer,left
const lab=!!$('cut')
globalThis.addEventListener?.('davinci-redraw', () => render());
function render(){
  const i=lab?+$('brain').value:1, op=$('cut')?.checked?'zero':'watch'
  const rows=probes[i](word,op), other=probes[1-i](word,op)
  const model=explain(rows[t-1],reports[i]), {x,m,y}=model.event
  const spent=retry(rows.slice(0,t))
  const host=spent?'The host spent its one retry at step '+spent+'.':t===1?'The host skips step one.':'The host still has one retry.'
  $('caption').textContent=model.sentence+' '+host
  $('time').max=word.length
  $('time').value=t
  const card=question($('ask').value,rows.slice(0,t))
  const why=i?'The lamp and stored bit '+(x===m?'match.':'differ.'):'Only the present lamp feeds this flag.'
  $('answer').textContent=[why,op==='zero'?'Every write is held at zero.':t===1?'The store starts at zero.':'The store holds step '+(t-1)+'.',host,card.alternatives.length+' possible one-step rules so far. '+card.test][$('ask').selectedIndex]
  $('detail').textContent=[model.hypothesis,why+' Read first, then write '+(op==='zero'?0:x)+'.',model.address+'\n'+model.evidence,'Table in 00 01 10 11 order\n'+model.equation,JSON.stringify(pair[i])+'\nlearner.js → execute, damage = '+(op==='zero')][$('level').selectedIndex]
  if(lab) $('compare').textContent='First difference on this path at step '+(rows.find(r=>r.y!==other[r.t-1].y)?.t??'—')+'. Both receive the same lamp and storage treatment.'
  P.ground(800,510)
  label('STEP  '+t,672,38,23)
  thread([180,105],[300,138])
  if(i)thread([180,201],[300,171])
  thread([414,155],[500,155])
  thread([530,155],[700,155])
  if(op==='watch')P.thread([145,106],[145,200],{bend:30,w:2})
  for(const [a,b,v,s] of [[152,100,x,'Lamp'],[152,204,m,'Stored'],[535,155,y,'Flag'],[700,155,+(spent===t),'Retry']]){
    bead(a,b,v,34)
    label(v,a,b,34)
    label(s,a,b+(b===100?-56:57),25)
  }
  P.circle(355,155,55,{w:2})
  P.circle(355,155,58,{w:1})
  label(i?'Differ?':'Lit?',355,155,26)
  label(op==='zero'?'held at 0':'one beat',63,154,18)
  label('→',615,145,30)
  label('Host takes the first 1 after step 1',590,83,21)
  const lanes=[['Lamp','x'],['Stored','m'],[lab?'Flag '+('PQ'[i]):'Flag','y'],...(lab?[[ 'Flag '+('PQ'[1-i]),'other']]:[])]
  left=Math.max(0,Math.min(t-5,word.length-10))
  lanes.forEach(([name,k],j)=>{
    const y=341+44*j
    label(name,78,y)
    thread([149,y],[760,y])
    rows.slice(left,left+10).forEach((r,n)=>{
      const x=180+n*61
      if(!j)label(r.t,x,300,r.t===t?29:19)
      bead(x,y,k==='other'?other[r.t-1].y:r[k])
    })
  })
  const col=180+(t-left-1)*61
  for(const d of [-25,25])thread([col+d,283],[col+d,495])
}
function pause(){
  clearInterval(timer)
  timer=null
  $('play').textContent='Play'
}
function visit(n){
  pause()
  $('verdict').textContent=''
  t=Math.min(word.length,Math.max(1,n))
  render()
}
$('time').oninput=e=>visit(+e.target.value)
$('ring').onclick=e=>{
  const box=e.target.getBoundingClientRect()
  if(e.offsetY/box.height>.53)visit(left+1+Math.round((800*e.offsetX/box.width-180)/61))
}
$('step').onclick=()=>visit(t+1)
$('back').onclick=()=>visit(t-1)
$('start').onclick=()=>visit(1)
$('play').onclick=()=>{
  if(timer)return pause()
  if(t===word.length)visit(1)
  $('play').textContent='Pause'
  timer=setInterval(()=>{t++;render();if(t>=word.length)pause()},740)
}
for(const id of ['cut','brain','ask','level'])if($(id))$(id).onchange=()=>visit(t)
for(const [x,id] of ['dark','lit'].entries())$(id).onclick=()=>{
  word=word.slice(0,t)+x
  visit(t+1)
  const y=probes[lab?+$('brain').value:1](word,$('cut')?.checked?'zero':'watch').at(-1).y
  const g=$('guess').value
  $('verdict').textContent=g===''?'':+g===y?'You called it.':'A surprise. Compare the two beads above.'
}
render()
if(lab){
  const r=await (await fetch('replay.json')).json()
  $('subject').onchange=()=>{
    const i=$('subject').selectedIndex
    $('story').textContent=[
      'At tick 48 the beat was expected. A plan still formed. At 49 the ring grew from four to six. Clear only the earlier error before sensing at 48 and it stays at four. Restore the run and it grows again. The simulated position is kept apart from the sensed beat.',
      'Replace the answer digit state with its opposite twin after block 15. Four digits move, but every Y survives. This does not tell us how the model chose to ask again.',
      'The first separating pair is 10. Count entries instead of distinct values and the observer picks 00, where both agree.'
    ][i]
    $('trace').textContent=JSON.stringify([{growth:r.growth,replay:r.replay},r.graft,r.mirror][i],null,2)
  }
  $('subject').onchange()
}
