import {profiles,round} from './dial.js'
const $=id=>document.getElementById(id)
const P=Pyro.kit($('board').getContext('2d'))
const label=(v,x,y,size=23)=>P.label(String(v),x,y,{size,align:'center',base:'middle'})
const cap=()=>+$('cap').value
const scenarios=[]
for(let a=0;a<16;a++)for(let b=a+1;b<16;b++)
  for(const t of [a,b])scenarios.push([a,b,t].map(n=>n.toString(2).padStart(4,'0')))
let trail=[],timer
function scene(i){
  return scenarios[(i*73+101)%240]
}
window.addEventListener('davinci-redraw', () => draw());
function draw(){
  const last=trail.at(-1), [a,b]=last?.pair??scene(0)
  P.ground(720,458)
  const point=(v,r)=>[181-r*Math.cos(v*Math.PI/1300),210-r*Math.sin(v*Math.PI/1300)]
  const spoke=(v,r,s,w)=>P.seg(...point(v,r),...point(v,s),{w})
  label(last?'Round '+trail.length:'Ready',180,32)
  for(let n=0;n<=1300;n+=25){
    spoke(n,n%100?133:124,141,n%100?1:2)
    if(n<(last?.spent??0))spoke(n,104,121,5)
  }
  const ceiling=last?.cap??cap()
  P.ball(...point(ceiling,150),8,{wash:Pyro.tint('moss',.6)})
  spoke(last?.spent??0,0,115,3)
  P.knot(181,210,9)
  label((last?.spent??0)+' / '+ceiling,181,250,32)
  label('work spent / limit',181,287,21)
  P.thread([350,26],[350,308])
  const x=j=>483+j*60
  for(let j=0;j<4;j++)label(j,x(j),36,21)
  function beads(name,values,y,start=0){
    label(name,405,y,21)
    for(let i=0;i<values.length;i++){
      const xx=x(i+start)
      P.circle(xx,y,15)
      if(+values[i])P.knot(xx,y,12)
    }
  }
  for(const col of last?.path??[])P.circle(x(col),36,19,{w:2})
  beads('A',a,82);beads('B',b,136)
  if(last?.query!=null)P.circle(x(last.query),last.truth===a?82:136,23,{w:3})
  P.thread([375,175],[698,175])
  beads('Guess',last?.outputs??[],215,1)
  beads('Truth',last?.jobs?last.truth.slice(1):[],270,1)
  last?.outputs.forEach((v,i)=>{if(v!==+last.truth[i+1])P.circle(x(i+1),215,22,{w:3})})
  P.thread([25,317],[695,317])
  label('Recent spending',125,356)
  label('0 to 1,300',125,394,20)
  P.seg(243,425,685,425)
  trail.slice(-20).forEach((r,i)=>{
    const xx=254+i*22,yy=425-r.spent/1300*85
    P.seg(xx,425,xx,yy,{w:3})
    P.ball(xx,yy,5,{wash:Pyro.tint(r.errors?'ember':'moss',.6)})
  })
  $('retry').disabled=!last
  $('note').textContent=last?last.reason+(last.query===null?'':' at place '+last.query)+' · '+last.spent+' spent · '+last.errors+' misses':'Choose a profile and step into the first encounter.'
  const sum=k=>trail.reduce((s,r)=>s+r[k],0).toLocaleString('en-US')
  $('spent').textContent=sum('spent');$('misses').textContent=sum('errors')+' / '+sum('jobs');$('net').textContent=sum('net')
  $('path').textContent=last?(last.ledger.thinking ? 'Decision cost '+last.ledger.thinking+' · '+(last.path.length?'Checked '+last.path.join(' → '):'No columns needed') : 'No valuation attempted')+' · Penalty '+last.fine+' · Net '+last.net:''
  $('bill').textContent=last?(Object.entries(last.ledger).filter(([,v])=>v).map(([k,v])=>k+' '+v).join(' · ')||'No work')+'. '+(last.cap-last.spent)+' unused.':'No work yet.'
}
function update(){
  $('meter').textContent=cap()
  for(const el of $('profiles').children)el.setAttribute('aria-pressed',+el.value===cap())
  $('hint').textContent=cap()<4?'Rest and let the jobs pass.':cap()<80?'Use the dark reflex for all three jobs.':cap()<+$('price').value+97?'Use stored patterns and free corrections.':'Enough to consider buying a reading.'
  if(!trail.length)draw()
}
for(const [name,value] of Object.entries(profiles)){
  const el=document.createElement('button')
  el.className='cc-btn';el.innerHTML=name+'<small>'+value+'</small>';el.value=value
  el.onclick=()=>{$('cap').value=value;update()}
  $('profiles').append(el)
}
function advance(){
  const [a,b,t]=scene(trail.length)
  trail.push(round([a,b],t,cap(),+$('price').value,!!$('clock').selectedIndex,+$('fine').value))
  draw()
  if(trail.length>=240)stopRun()
  $('step').disabled=$('run').disabled=trail.length>=240
}
function stopRun(){clearInterval(timer);timer=null;$('run').textContent='Run'}
$('cap').oninput=$('price').onchange=update
$('run').onclick=()=>{if(timer)return stopRun();$('run').textContent='Pause';timer=setInterval(advance,850)}
$('step').onclick=()=>{stopRun();advance()}
$('retry').onclick=()=>{stopRun();trail.pop();advance()}
$('reset').onclick=()=>{stopRun();trail=[];$('step').disabled=$('run').disabled=false;draw()}
update()
