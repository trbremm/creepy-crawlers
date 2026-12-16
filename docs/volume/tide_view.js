const $=id=>document.getElementById(id),canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d')
ctx.scale(2,2)
const P=Pyro.kit(ctx), feeding=typeof Plankton!=='undefined', T=feeding?Plankton:Tide,seed=11
let pop,gen,worlds,paused=false,focus,poke=-1
function begin(){
  worlds=[2.4,1].map(f=>pop.map(g=>T.birth(g,seed*10000+gen*177)))
  focus=worlds[0][0];poke=-1
}
function reset(){
  const r=T.random(seed*72071)
  gen=0;pop=Array.from({length:20},()=>T.founder(r))
  $('flow').value=100;begin();draw()
}
function tick(){
  const rate=Number($('flow').value)/100
  for(let w=0;w<2;w++)for(const b of worlds[w])if(b.health>0)
    T.step(b,rate*(w?1:2.4),b===focus?poke:-1)
  poke=-1
  if(focus.health<=0)focus=worlds[0].find(b=>b.health>0)||worlds[1].find(b=>b.health>0)
  if(!focus){
    pop=T.breed(seed,gen,'learn',pop,worlds[0].map((b,i)=>(b.t+worlds[1][i].t)/2))
    gen++;begin()
  }
}
function draw(){
  const b=focus,R=114,X=380,Y=211+b.y*R
  const w=worlds[0].includes(b)?0:1, id=worlds[w].indexOf(b)
  P.ground(760,500)
  const banks=[-1,1].map(s=>Array.from({length:153},(_,i)=>
    [5*i,211+R*T.bank(b.x+(5*i-X)/R,s,b)]))
  P.wash(c=>{for(const pt of [...banks[0],...banks[1].slice().reverse()])c.lineTo(...pt)},'sea',.15)
  for(let i=0;i<42;i++){
    const x=((i*193-110*b.x)%850+850)%850-50,y=211+87*Math.sin(13*i)
    P.thread([x,y],[x+24+i%5*11,y-3],{a:.28,sag:5*Math.sin(i+b.x),seed:i})
  }
  banks.forEach((line,i)=>{
    const y=i?410:0
    P.hatchPoly([...line,[760,y],[0,y]],{gap:4,a:.32,ang:i?-.85:.85,seed:i+3})
    P.line(line,{w:2.3})
    P.line(line.map(([x,y])=>[x,y+(i?4:-4)]),{a:.5})
  })
  const rim=Array.from(b.u,(u,i)=>[X+R*(1+u)*T.cos[i],Y+R*(1+u)*T.sin[i]])
  const pos=b.cells.map((c,i)=>{
    const angle=Math.PI*c.x/6,r=R*(.57+.12*(i%3))*(1+b.u[c.p]*(1-c.f)+b.u[c.q]*c.f)
    return [X+r*Math.cos(angle),Y+r*Math.sin(angle)]
  })
  P.wash(c=>{for(const pt of rim)c.lineTo(...pt)},'ochre',.28)
  P.line(rim,{close:true,w:2.7})
  rim.forEach(([x,y],i)=>{
    P.thread([X,Y],[x,y],{a:.27,seed:i})
    P.knot(x,y,2.4+8*b.muscle[i])
  })
  b.cells.forEach((c,i)=>{
    for(const e of c.links) P.thread(pos[i],pos[e.j],{a:.21+.6*b.a[e.j],sag:10+(i%6)*3,seed:i})
    if(c.motor)P.thread(pos[i],rim[c.f<.5?c.p:c.q],{a:.55,w:1+3*b.a[i]})
  })
  pos.forEach(([x,y],i)=>P.ball(x,y,3.8+6*b.a[i],{seed:i,wash:Pyro.tint('ember',b.a[i]),n:7}))
  P.ball(X,Y,7,{n:16})
  if(feeding){
    for(const f of b.beads){
      const x=X+R*(f.x-b.x), y=211+R*f.y
      if(f.patch>=0){
        P.circle(x,y,18,{w:1.6})
        P.thread([x,y],rim[f.patch],{w:2,a:.8})
      }
      P.ball(x,y,T.radius*R,{wash:Pyro.tint('moss',.68),n:16})
      P.knot(x,y,1+6*Math.sqrt(f.left/15))
    }
    $('meal').textContent='Absorbed  '+b.taken.toFixed(2)+'   ·   '+b.touchTicks+' contact tick'+(b.touchTicks===1?'':'s')
  }
  ctx.fillStyle='#f6e8ca';ctx.fillRect(0,410,760,90)
  P.label('Generation '+gen+'   /   '+(w?'gentle':'rough')+' water   /   ring '+(id+1),22,440,{size:20,bold:true})
  P.label('Reserve  '+Math.max(0,b.health).toFixed(2)+(feeding?'':' of 12'),736,440,{align:'right',size:19})
  const sorted=b.cells.map((c,i)=>i).sort((i,j)=>b.cells[i].x-b.cells[j].x)
  sorted.forEach((i,j)=>{
    const x=35+30*j
    P.seg(x,482,x,480-24*b.a[i],{w:2});P.ball(x,478-20*b.a[i],4+4*b.a[i],{wash:Pyro.tint('ember',b.a[i]),n:4})
    if(b.cells[i].motor)P.knot(x,491,1.9)
  })
  $('readout').textContent='Tick '+b.t
  $('flowValue').textContent=$('flow').value+'%'
  $('stats').textContent=b.cells.length*b.cells[0].links.length+' links · '+b.a.filter(a=>a>.01).length+' cells above 1%'
}
canvas.onpointerdown=e=>{
  const r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)*760/r.width-380,y=(e.clientY-r.top)*500/r.height-211-focus.y*114
  poke=(Math.round(Math.atan2(y,x)*6/Math.PI)+12)%12
  tick();draw()
}
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Resume':'Pause'}
$('next').onclick=()=>{const old=gen;while(old===gen)tick();draw()}
$('reset').onclick=reset
$('flow').oninput=draw
if(feeding){
  $('bead').onclick=()=>{T.drop(focus,focus.y);tick();draw()}
  $('step').onclick=()=>{paused=true;$('pause').textContent='Resume';tick();draw()}
}
reset()
setInterval(()=>{if(!paused){tick();draw()}},100)
