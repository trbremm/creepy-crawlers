const $=id=>document.getElementById(id),canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d')
ctx.scale(2,2)
const P=Pyro.kit(ctx),{sin,cos,PI}=Math
const inherited=typeof learningGenes!=='undefined'
let pond=true,b,paused=false,probe=null,ray=null,remaining=0,path=[],life=null
const water=()=>Number($('power').value)/100
function reset(run=false){
  const k=pond?'polyp':'larva'
  life=inherited&&run===true?{world:Seasons.course(7358531,k),fuel:12,hits:0}:null
  const genes=inherited?{...habitatGenes[k],learning:learningGenes[k]}:habitatGenes[k]
  b=Habitats.create(genes,k,'live',life?life.world.roll:.46)
  b.net.plastic.enabled=!inherited
  if(inherited){
    $('practice').textContent=pond?'Touch the middle and watch the motor bars fall. The receptors here stay fixed.':'Try dim light. When both eyes have adjusted, press Dark. Watch the motor bars fade while the eyes remember.'
    $('hint').textContent=pond?'An approaching ripple can precede a collision. Shortening costs energy, but staying tall can cost more.':'The current pushes against the swimmer. Swimming toward light reduces the energy it loses.'
    $('lesson').textContent='Cells inherit a rule for changing sensitivity. The changes themselves start at zero.'
    $('genes').tBodies[0].innerHTML=['R','I','M'].map((role,i)=>{
      const cells=b.net.cells.filter(c=>c.role===role),rule=genes.learning[role]
      const count=cells.filter(c=>c.learn).length
      return '<tr><td>'+['Sense','Relay','Motor'][i]+'</td><td>'+count+'/'+cells.length+
        '</td><td>'+(count?Math.round(rule.rate*100)+'%':'—')+'</td><td>'+
        (count?(2**rule.half).toFixed(1)+' ticks':'—')+'</td></tr>'
    }).join('')
  }
  remaining=0;probe=null;ray=null;path=[]
  draw()
}
function choose(p){
  pond=p
  $('pond').setAttribute('aria-pressed',p)
  $('sea').setAttribute('aria-pressed',!p)
  $('title').textContent=p?'A foot on a leaf':'A turning eyespot'
  $('hint').textContent=p?'Touch the column at any height. Follow the contraction down to the foot. Try a lighter touch as it recovers.':'Tap around the swimmer to aim distant light. The view travels with the larva. Watch the two eyes roll in and out of the light.'
  $('strength').textContent=p?'Pressure':'Brightness'
  $('faint').textContent=p?'Faint tap · 2%':'Dim light · 3%'
  $('practice').textContent=p?'Try a faint tap. Wait for the probe to lift and tap again. Which part wakes up first?':'Try dim light. Each eye learns as it rolls into shadow. Aim the light elsewhere, then turn up the brightness.'
  $('power').value=p?87:85
  $('action').textContent=p?'Touch middle':'Aim light'
  $('clear').textContent=p?'Lift':'Dark'
  $('lesson').textContent=p?'Start at the foot and read to the crown. Each third has four cells. Try Step after a touch to see how long the other end takes to respond.':'Six cells serve each side. The brighter eye slows nearby cilia. The faster side keeps pushing, turning the swimmer. The thin line behind it traces its path.'
  $('biology').innerHTML=p?'Freshwater <i>Hydra</i> attach to surfaces. In <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC8324302/">local pressure tests</a> the whole body could contract. The three equal skin patches here omit the real variation in sensitivity.':'Young <i>Platynereis dumerilii</i> swim in marine plankton. <a href="https://pubmed.ncbi.nlm.nih.gov/19020621/">Shining light on one eyespot</a> reduces local flow. Here a shaded eye senses brightness as the body rolls in three dimensions.'
  reset()
}
function tick(){
  if(life){
    if(life.fuel<=0)return
    const duration=life.world.events[0].duration,i=b.t%duration
    const e=life.world.events[Math.floor(b.t/duration)]
    if(!e){takeOver();draw();return}
    if(!pond){path.push(b.xyz);if(path.length>110)path.shift()}
    probe=pond?e.cue:null;remaining=pond?Math.max(0,8-i):0;ray=pond?null:e.cue
    $('power').value=Math.round(e.power*100)
    const result=Seasons.advance(b,e,i)
    life.obstacle=pond&&e.danger&&i<17?{x:360+34*(i-10),y:322-76*e.clearance}:null
    life.hits+=+result.hit;life.fuel-=result.loss
    if(life.fuel<=0){paused=true;$('pause').textContent='Resume'}
  }else if(pond){
    b.step(remaining>0?probe:null,water())
    if(remaining>0)remaining--
  }else{
    path.push(b.xyz)
    if(path.length>110)path.shift()
    b.step(ray,water())
  }
  draw()
}
function hydra(){
  const base=322,scale=76,top=base-scale*b.length.reduce((a,v)=>a+v,0)
  const leaf=[[44,360],[156,332],[301,312],[450,318],[567,335],[699,360]]
  P.tube(leaf,[2,14,24,21,15,2],{wash:Pyro.tint('moss',.28)})
  P.curve(leaf,{w:1.6})
  for(let i=0;i<20;i++){
    const x=136+i*22,y=318+.00038*(x-350)**2
    P.thread([x,y],[x+27,y-16],{a:.58})
  }
  P.ball(360,base,32,{ry:8,wash:Pyro.tint('moss',.3)})
  const points=[],radii=[]
  for(let j=0;j<=18;j++){
    const i=Math.min(2,Math.floor(j/6)),frac=j/6-i
    const y=base-scale*(b.length.slice(0,i).reduce((a,v)=>a+v,0)+frac*b.length[i])
    points.push([360+3*sin(j*.44),y]);radii.push(18/Math.sqrt(b.length[i])+3*cos(j*.65))
  }
  P.tube(points,radii,{wash:Pyro.tint('moss',.23)})
  for(let i=0;i<3;i++){
    const y=base-scale*b.sites[i],d=b.drive[i]||0
    P.thread([335,y],[385,y],{sag:4,w:1+3*d})
    P.ball(360,y,3+6*d,{wash:Pyro.tint('ember',d)})
    P.label(['foot','middle','crown'][i],241,y+5,{size:16,align:'right'})
    P.thread([250,y],[326,y])
  }
  for(let i=0;i<8;i++){
    const h=(i-3.5)/3.5
    const pts=Array.from({length:15},(_,j)=>{
      const t=j/14
      return [360+11*h+h*t*121+9*sin(t*6+i+.08*b.t)*t,
        top-5-t*(62+12*cos(i*4))+h*h*t*t*92+7*sin(i+5*t+b.t*.09)*t]
    })
    P.tube(pts,pts.map((_,j)=>3.7-.18*j),{seed:12+i,wash:Pyro.tint('moss',.22)})
  }
  P.ball(360,top,19,{ry:9,wash:Pyro.tint('moss',.32)})
  if(remaining){
    const y=base-scale*probe
    P.arrow(531,y,400,y,{w:1.8})
    P.ball(391,y,6+8*water(),{wash:Pyro.tint('ember',.55)})
  }
  $('reading').textContent='Shortening from foot to crown '+b.length.map(v=>Math.round(100*(1-v))+'%').join(' · ')
}
function larva(){
  const x=360,y=176,h=b.h,s=b.side,ang=Math.atan2(h[1],h[0])
  if(path.length>1)P.line(path.map(p=>[x+3*(p[0]-b.xyz[0]),y+3*(p[1]-b.xyz[1])]),{a:.6,w:1.7})
  if(ray){
    const d=Math.min(274/Math.abs(ray[0]),137/Math.abs(ray[1]))
    const X=x+d*ray[0],Y=y+d*ray[1]
    P.ball(X,Y,14,{wash:Pyro.tint('ochre',water())})
    for(let i=0;i<14;i++){
      const a=i*PI/7
      P.seg(X+19*cos(a),Y+19*sin(a),X+30*cos(a),Y+30*sin(a),{a:water()})
    }
    P.thread([X,Y],[x,y],{sag:0,a:.45})
  }
  ctx.save();ctx.translate(x,y);ctx.rotate(ang)
  P.ball(0,0,81,{ry:55,n:170,wash:Pyro.tint('ochre',.19)})
  P.ball(-22,0,39,{ry:28,n:74,wash:Pyro.tint('rust',.14)})
  P.curve([[9,-54],[29,-28],[31,8],[23,40],[9,54]],{w:2.5})
  const lateral=-s[0]*sin(ang)+s[1]*cos(ang)
  for(let i=0;i<38;i++){
    const phase=i*PI/19, offset=sin(phase),v=offset*lateral+cos(phase)*s[2]
    const slow=b.drive[v>0?0:1]||0, reach=25-15*slow
    const X=10+19*cos(phase),Y=54*offset
    P.curve([[X,Y],[X-6,Y+reach*.7*offset],[X-16+7*sin(.9*b.t+i),Y+reach*offset]],{a:cos(phase)>0?.83:.28,w:1.4})
  }
  for(const sign of [-1,1]){
    const i=sign===1?0:1
    P.ball(48,sign*34*lateral,8,{wash:Pyro.tint('ember',b.input[i]||0),a:sign*s[2]>0?.9:.45})
    P.knot(47,sign*34*lateral,3.8)
  }
  P.arrow(82,0,104,0,{w:1.8});ctx.restore()
  $('reading').textContent=(ray?'Heading error '+Math.round(Math.acos(Math.max(-1,Math.min(1,Habitats.dot(h,ray))))*180/PI)+'°':'Dark water')+' · Light '+[0,1].map(i=>Math.round(100*(b.input[i]||0))+'%').join(' / ')
}
function draw(){
  P.ground(720,inherited?550:470)
  P.wash(c=>c.rect(0,0,720,354),'sea',.10)
  ctx.save();ctx.beginPath();ctx.rect(0,0,720,354);ctx.clip()
  for(let i=0;i<44;i++){
    const x=((i*161+(pond?b.t*.6:-b.xyz[0]*3))%760+760)%760-40
    const y=((i*93-b.xyz[1]*3)%350+350)%350
    P.thread([x,y],[x+19+i%7*4,y],{a:.18,seed:i})
  }
  if(pond)hydra();else larva()
  if(life?.obstacle){
    const {x,y}=life.obstacle
    P.tube([[x-46,y-17],[x-12,y-11],[x,y-6],[x+23,y-13]],[2,5,6,2],{seed:95})
  }
  ctx.restore()
  P.seg(0,354,720,354,{a:.52})
  const cells=b.net.cells,X=i=>52+i*56
  cells.forEach(c=>{for(const o of c.incoming){
    if(c.role==='R'||o.role==='M')continue
    P.thread([X(c.id),414],[X(o.id),414],{sag:-24*Math.abs(c.id-o.id),w:1+2*o.signal,a:.34+.58*o.signal})
  }})
  cells.forEach(c=>{
    const i=c.id,r=c.role
    P.ball(X(i),414,11+6*c.signal,{seed:i,n:4,wash:Pyro.tint(r==='R'?'moss':r==='M'?'ember':'sea',.23+.6*c.signal)})
    P.label(r,X(i),419,{size:15,bold:true,align:'center'})
  })
  const names=pond?['Foot','Middle','Crown']:['First side','Opposite side']
  names.forEach((v,i)=>P.label(v,24+672*(i+.5)/names.length,454,{size:16,align:'center'}))
  $('clock').textContent='Tick '+b.t
  $('amount').textContent=$('power').value+'%'
  if(inherited){
    $('life').textContent=life&&life.fuel>0?'Take over':'Run a life'
    $('fuel').textContent=life?(life.fuel>0?'Reserve '+life.fuel.toFixed(2)+(pond?' · Hits '+life.hits:''):'Life ended at tick '+b.t):'Free play'
    $('gain').textContent='Shared pool '+(100*b.net.plastic.level).toFixed(1)+'% of capacity'
    cells.forEach(c=>{
      const x=X(c.id),y=496
      P.seg(x-12,y,x+12,y,{a:.46,w:1})
      if(!c.learn)return
      P.seg(x,y-20,x,y+20,{a:.24,w:1})
      const end=y-20*Math.sign(c.memory)*Math.sqrt(Math.abs(c.memory)/6)
      P.seg(x,y,x,end,{w:6,a:.78})
      P.knot(x,end,3)
    })
    P.label('Remembered change     ↑ more sensitive      ↓ less sensitive',360,540,{align:'center',size:16})
    return
  }
  $('gain').textContent=names.map((name,i)=>{
    const receptor=cells.find(c=>c.read&&c.patch===i)
    return name+' '+receptor.sensitivity.toFixed(1)+'×'
  }).join(' · ')
}
function takeOver(){
  life=null
}
function stimulate(y,x){
  takeOver()
  if(pond){probe=Math.max(.1,Math.min(2.9,(322-y)/76));remaining=8}
  else{const a=Math.atan2(y-176,x-360);ray=[cos(a),sin(a),0]}
  tick()
}
canvas.onpointerdown=e=>{
  const r=canvas.getBoundingClientRect(),y=(e.clientY-r.top)*canvas.height/2/r.height
  if(y<354)stimulate(y,(e.clientX-r.left)*720/r.width)
}
$('pond').onclick=()=>choose(true)
$('sea').onclick=()=>choose(false)
$('action').onclick=()=>pond?stimulate(216,360):stimulate(ray&&ray[1]<0?310:38,410)
$('faint').onclick=()=>{
  $('power').value=pond?2:3
  $('action').click()
}
$('forget').onclick=()=>{b.net.forget();draw()}
$('clear').onclick=()=>{takeOver();remaining=0;ray=null;tick()}
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Resume':'Pause'}
$('step').onclick=()=>{paused=true;$('pause').textContent='Resume';tick()}
$('reset').onclick=reset
$('power').oninput=()=>{takeOver();draw()}
if(inherited)$('life').onclick=()=>{
  if(life&&life.fuel>0){takeOver();draw();return}
  reset(true);paused=false;$('pause').textContent='Pause'
}
choose(!inherited)
setInterval(()=>{if(!paused)tick()},115)
