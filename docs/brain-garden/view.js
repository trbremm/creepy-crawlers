'use strict'
const el=id=>document.getElementById(id)
const pond=el('pond'),ctx=pond.getContext('2d'),P=Pyro.kit(ctx)
const b=el('brain').getContext('2d'),B=Pyro.kit(b)
const {ink,tint,hn}=Pyro,colors=['ember','sea','moss','plum']
let d=makeDish(),chosen=0,paused=false,speed=1,drag=-1
const bed=document.createElement('canvas')
bed.width=1200;bed.height=795
const bg=bed.getContext('2d'),K=Pyro.kit(bg)
bg.scale(1.5,1.5)
K.ground(800,530)
for(let i=0;i<15;i++)K.smudge(hn(i)*800,hn(i+8)*530,160,100,{tint:'sea',a:.16})
// Etched tide lines and shoreline fronds
for(let i=0;i<62;i++){
  let x=hn(i+18)*800,y=hn(i+30)*530
  const path=[]
  for(let k=0;k<75;k++){
    path.push([x,y])
    const [u,v]=current(x,y,1);x+=u*.065;y+=v*.065
  }
  K.line(path,{a:.105,w:.8,ends:false})
}
for(let i=0;i<40;i++){
  bg.save()
  const x=i%2?hn(i)*800:i%4?797:3,y=i%2?i%4===1?528:2:hn(i+25)*530
  bg.translate(x,y);bg.rotate(Math.atan2(265-y,400-x)+(hn(i+88)-.5)*1.6)
  const l=20+hn(i+10)*74
  K.line([[0,0],[l*.4,9],[l,0]],{w:1,a:.6})
  for(let k=1;k<10;k++){
    const u=l*k/11
    for(const s of [-1,1]){
      const r=3+Math.sin(k*.31)*l*.068
      K.circle(u,Math.sin(k*.29)*4+s*r*.69,r,{ry:r*.32,rot:s*.81,a:.56,w:.7,fill:tint(i%3?'moss':'ochre',.19)})
    }
  }
  K.stipple(0,0,25,{n:30});bg.restore()
}
const letters='ABC'
function label(g,str,x,y,size=15){
  g.font='bold '+size+'px Georgia';g.textAlign='center';g.fillStyle=ink();g.fillText(str,x,y)
}
function draw(){
  ctx.setTransform(1.5,0,0,1.5,0,0);ctx.drawImage(bed,0,0,800,530)
  const t=d.tick/60,focus=d.cells[chosen]
  for(let i=0;i<190;i++){
    const x=hn(i+20)*800,y=hn(3*i+9)*530,[u,v]=current(x,y,d.tide)
    const f=((t*.53+hn(i))%1)-.5
    P.seg(x+u*f,y+v*f,x+u*(f+.15),y+v*(f+.15),{w:1.4,a:.35*(1-4*f*f),ends:false})
  }
  d.fruit.forEach(({x,y,old,burst},i)=>{
    const on=i===focus.target,age=d.tick-burst
    if(age<45)P.circle(...old,14+age,{a:1-age/45})
    if(on){
      P.smudge(x,y,60,60,{tint:colors[i],a:.53})
      P.circle(x,y,32+4*Math.sin(5*t),{a:.68,w:1.2})
      P.circle(x,y,40+4*Math.sin(5*t),{a:.3,w:.9})
    }
    for(let k=0;k<8;k++){
      const a=k*TAU/8+t*.18
      P.circle(x+16*Math.cos(a),y+16*Math.sin(a),9,{ry:4,rot:a,w:1,fill:tint(colors[i],on?.63:.22)})
    }
    P.circle(x,y,14,{fill:'#f9e9c6',w:1.6});label(ctx,letters[i],x,y+6,18)
  })
  for(const c of d.cells){
    const col=colors[c.id],{x,y}=c
    P.trail(c.trail,{w:6,a:.6,tint:col})
    P.trail(c.trail,{w:1.3,a:.8})
    ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(c.vy,c.vx))
    if(c===focus)P.circle(0,0,27,{a:.6,w:1})
    for(let k=-1;k<=1;k++){
      const pts=[]
      for(let j=0;j<13;j++)pts.push([-10-3*j,k*(5+j*.7)+Math.sin(j*.52-t*8+k)*j*.5])
      P.line(pts,{w:1.1,a:.82,ends:false})
    }
    P.smudge(3,5,26,19,{a:.32})
    P.circle(0,0,20,{ry:15,fill:'#f5dfb0',w:1.8})
    P.circle(0,0,17,{ry:12,fill:tint(col,.46),w:.9})
    P.stipple(0,0,15,{ry:11,n:26})
    P.ball(4,0,6,{seed:c.id})
    for(let k=0;k<8;k++)P.knot(4+9*Math.cos(k*TAU/8),9*Math.sin(k*TAU/8),.6+1.6*c.g[k])
    for(let k=-5;k<=5;k++){
      const a=k*.37
      P.seg(18*Math.cos(a),14*Math.sin(a),24*Math.cos(a+Math.sin(t*9)*.1),19*Math.sin(a),{w:.8})
    }
    ctx.restore()
    label(ctx,c.name+(d.tick-c.last<50?' +1':''),x,y<42?y+42:y-31,15)
  }
  B.ground(640,340)
  b.save();b.scale(2,2)
  const nodes=[[24,55],[24,109],[58,39],[58,82],[58,125],[94,39],[94,82],[94,125]]
  nodes.forEach(([x,y],i)=>{
    for(let j=0;j<3;j++){
      const q=nodes[(embryo.gi[i]>>(5*j)&31)-1]
      if(q)B.thread(q,[x,y],{a:.46,sag:2})
    }
  })
  nodes.forEach(([x,y],i)=>B.circle(x,y,9,{fill:tint(colors[chosen],.13+.84*focus.g[i])}))
  B.seg(119,17,119,150,{a:.4})
  for(const p of focus.units){
    const x=129+p.x*.22,y=17+p.y*.23
    b.strokeStyle=ink(.3+p.w*.7);b.beginPath();b.moveTo(x,y);b.lineTo(x+p.u*.12,y+p.v*.12);b.stroke()
    b.beginPath();b.arc(x,y,1.4+p.w*2,0,TAU);b.fillStyle=p.w>.1?ink():tint(colors[chosen],.62);b.fill()
  }
  B.circle(129+focus.x*.22,17+focus.y*.23,7,{w:1.3})
  label(b,'Comparisons',60,156,12);label(b,'Current memory',218,156,12);b.restore()
  el('clock').textContent=Math.floor(t)+' s  ·  4 cells'
  el('count').textContent=(8+focus.units.length)+' / 392 units'
  el('who').textContent=focus.name
  el('reads').textContent=d.word+' → '+focus.code
  el('call').textContent=(focus.target<0?'Exploring':'Chasing '+letters[focus.target])+' · '+(d.auto?'next signal in '+Math.ceil(16-t%16)+' s':'manual signals')
  el('status').textContent=focus.meals+' fruit caught · '+focus.units.length+' memories · '+Math.round(focus.error)+' px/s drift error'
  Array.from(el('signals').children).forEach((btn,i)=>{
    btn.setAttribute('aria-pressed',i===3?d.auto:d.word[i]==='1')
    if(i<3)btn.textContent=letters[i]+' '+d.word[i]
  })
  Array.from(el('names').children).forEach((btn,i)=>btn.setAttribute('aria-pressed',chosen===i))
}
function toggle(){paused=!paused;el('pause').textContent=paused?'Resume':'Pause'}
el('pause').onclick=toggle
el('speed').onclick=()=>{speed=speed===4?1:speed*2;el('speed').textContent=speed+'× speed'}
el('reset').onclick=()=>{d=makeDish();chosen=0;drag=-1;if(paused)toggle();el('reverse').textContent='Reverse tide ↻';draw()}
el('reverse').onclick=()=>{d.tide*=-1;el('reverse').textContent='Reverse tide '+(d.tide>0?'↻':'↺');draw()}
el('auto').onclick=()=>{d.auto=!d.auto;draw()}
for(let i=0;i<4;i++){
  el('names').children[i].onclick=()=>{chosen=i;draw()}
  if(i<3)el('signals').children[i].onclick=()=>{
    d.auto=false;const w=d.word.split('');w[i]=1-w[i];d.word=w.join('');draw()
  }
}
function point(e){
  const r=pond.getBoundingClientRect()
  return [(e.clientX-r.left)*800/r.width,(e.clientY-r.top)*530/r.height]
}
pond.onpointerdown=e=>{
  const [x,y]=point(e),near=o=>Math.hypot(x-o.x,y-o.y)<31
  drag=d.fruit.findIndex(near)
  if(drag<0){
    const cell=d.cells.find(near)
    if(cell){chosen=cell.id;draw();return}
    drag=d.cells[chosen].target
    if(drag<0)drag=0
  }
  pond.setPointerCapture(e.pointerId);pond.onpointermove(e)
}
pond.onpointermove=e=>{
  if(drag<0)return
  const [x,y]=point(e)
  Object.assign(d.fruit[drag],{x:Math.max(33,Math.min(x,767)),y:Math.max(33,Math.min(y,497))});draw()
}
pond.onlostpointercapture=()=>drag=-1
let prev=0,acc=0
function frame(now){
  if(now-prev>=32){
    if(!paused&&!document.hidden){
      acc+=Math.min(100,now-prev)*.06*speed
      while(acc>=1){step(d);acc--}
      draw()
    }
    prev=now
  }
  requestAnimationFrame(frame)
}
draw();requestAnimationFrame(frame)
