import {answer,identify,names,prompt,probes} from './words.js'

const el=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d')
ctx.scale(2,2)
const P=Pyro.kit(ctx)
const label=(s,x,y,size=23,bold=false)=>P.label(String(s),x,y,{size,align:'center',base:'middle',bold})
const place=(x,i,r)=>[x+Math.sin(i*Math.PI/4)*r,153-Math.cos(i*Math.PI/4)*r]
const verdict=['Unfamiliar replies','Both straight','Inner slipped one','Outer slipped one','Both slipped one']

function wheel(x,n,title,wash){
  for(const r of [78,84,108])P.circle(x,153,r,{w:r===84?2:1,seed:x+r})
  for(let i=0;i<8;i++){
    const [a,b]=place(x,i,92), [u,v]=place(x,i,45)
    P.thread([u,v],[a,b],{bend:7,w:1.6})
    P.ball(a,b,17,{wash:Pyro.tint(i===n?wash:'ochre',i===n?.58:.10),n:8,seed:a})
    if(i===n)P.circle(a,b,21,{w:2.5})
    label(i,a,b,22,i===n)
  }
  P.tube([[x,153],place(x,n,70)],[8,2])
  P.ball(x,153,37,{wash:Pyro.tint(wash,.17),seed:x,n:25})
  label('+'+n,x,153,32,true)
  label(title,x,295,29,true)
}
globalThis.addEventListener?.('davinci-redraw', () => paint());
function paint(){
  const seed=+el('seed').value, a=+el('inner').value,b=+el('outer').value
  const ask=q=>answer(seed,a,b,q), straight=q=>answer(seed,0,0,q)
  const replies=probes.map(ask), diagnosis=identify(replies)
  P.ground(720,530)
  for(const i of [-1,1]){
    P.thread([283,153+i*33],[437,153-i*33],{bend:8*i,w:2})
    for(let j=0;j<4;j++){
      const sign=i*(j%2?1:-1)
      P.leg([[351+6*j,153],[338+11*j,153+i*(29+5*j)],[329+j*17+sign*7,153+i*(45+7*j)]],2)
    }
  }
  P.ball(360,144,17,{wash:Pyro.tint('moss',.28),seed:6})
  P.ball(360,169,12,{wash:Pyro.tint('ochre',.18),seed:9})
  P.knot(355,172); P.knot(365,172)
  wheel(174,a,'Inner','moss')
  wheel(546,b,'Outer','ochre')
  P.thread([42,324],[678,324],{bend:4})
  probes.forEach((q,i)=>{
    const y=367+60*i
    label(prompt(q),190,y,27)
    P.thread([343,y],[531,y],{bend:(i-1)*15,w:1.6})
    P.ball(437,y+(i-1)*7,8,{wash:Pyro.tint('moss',.27)})
    label(names[replies[i]],602,y,31,true)
  })
  el('a').textContent=a
  el('b').textContent=b
  const summary=replies.map(i=>names[i]).join(' · ')
  canvas.setAttribute('aria-label','Inner '+a+', outer '+b+'. Replies: '+summary)
  el('report').textContent='Listener — '+verdict[diagnosis]+'. '+summary+'.'
  const q=+el('fourth').value
  el('q').textContent=q
  el('extra').textContent=prompt(q)+' → '+names[ask(q)]+'\nWith straight wheels → '+names[straight(q)]
  el('find').disabled=!a&&!b
}
function set(a,b){
  el('inner').value=a
  el('outer').value=b
  paint()
}
el('trick').onclick=()=>{el('seed').value='11';set(6,3)}
el('twin').onclick=()=>{el('seed').value='29';set(0,0)}
el('reset').onclick=()=>set(0,0)
el('find').onclick=()=>{
  const seed=+el('seed').value
  for(let i=1;i<=512;i++){
    const q=(+el('fourth').value+i)%512
    if(answer(seed,+el('inner').value,+el('outer').value,q)!==answer(seed,0,0,q)){
      el('fourth').value=q
      paint()
      return
    }
  }
  el('extra').textContent='All 512 replies match the straight wheels.'
}
canvas.onclick=e=>{
  const r=canvas.getBoundingClientRect(),x=720*(e.clientX-r.left)/r.width,y=530*(e.clientY-r.top)/r.height
  const id=x<360?'inner':'outer'
  if(Math.hypot(x-(x<360?174:546),y-153)>120)return
  el(id).value=(+el(id).value+1)%8
  paint()
}
for(const id of ['inner','outer','seed','fourth'])el(id).oninput=paint
paint()
document.fonts.ready.then(paint)
