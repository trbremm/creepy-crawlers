const stops=[
  [1,'One rule, many legs','A crawler began with each leg on its own clock. Four of six runs settled into alternating steps. In the other two, every foot left the ground together.','notes/#legs','Meet the walkers'],
  [3,'The open side','A crawler saw which end of a wall was open. Could it remember when the clue disappeared? Nine out of nine memory parts carried the answer from school into the wall world without retraining.','notes/#memory','Visit the memory school'],
  [4,'A second into the future','Where will the tip of an arm be a second from now? Across three training runs, the prediction for an eight-segment tentacle came within seven to eight centimetres.','tentacle/','Move the tentacle'],
  [7,'The loop with a twist','A carry had to travel from the last digit back to the first and change sides on the way. A seam in the loop gave it that twist. All six runs got the sums exactly right out to 128 bits.','volume/seams.html','Try a seam'],
  [9,'A spider in the gaps','Where should the spider lay its next thread? Two nearly equal gaps could light up together. The spider aimed between them and the threads bunched up. All eight learned parts missed the target, so the web spinner kept its hand-written rule.','spider/','Watch the web spinner'],
  [12,'A gentler grip','When the tentacle strained, we let its grip soften. It still delivered all twelve nearby catches. At a distance, early slips rose from two to six in twelve tries. Neither grip brought a distant catch home.','tentacle/','Try the tentacle'],
  [14,'The hidden crossing','Two twists bring you back to your starting side. A straight path does too. Flip the signal halfway and they still agree. Force it to zero there instead, and the second twist gives the game away.','volume/relations.html','Find the twists']
]
const $=q=>document.querySelector(q)
const wall=$('canvas'), ctx=wall.getContext('2d'), pen=Pyro.kit(ctx)
const rock=document.createElement('canvas')
let day, frame, last=0, paused=matchMedia('(prefers-reduced-motion: reduce)').matches
const light={x:.64,y:.49}, moth={x:.8,y:.7}
const buttons=stops.map(([date,title],i)=>{
  const button=document.createElement('button')
  button.textContent=date
  button.setAttribute('aria-label',date+' December, '+title)
  button.title=title
  button.onclick=()=>select(i)
  button.onkeydown=e=>{
    const jump={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:stops.length-1}[e.key]
    if(jump===undefined)return
    e.preventDefault()
    const next=Math.max(0,Math.min(stops.length-1,jump))
    buttons[next].focus()
    select(next)
  }
  $('nav').append(button)
  return button
})
function select(i){
  const [date,title,story,url,action]=stops[i]
  day=date
  const stamp='2026-12-'+String(day).padStart(2,'0')
  $('time').dateTime=stamp
  $('time').textContent=day+' December   ·   '+(i+1)+' of '+stops.length
  $('h2').textContent=title
  $('#story').textContent=story
  $('#visit').href='../'+url
  $('#visit').textContent=action+' ↗'
  $('#source').href='../journal/#d'+stamp
  wall.setAttribute('aria-label',title+'. A painted cave wall with a moth following the light.')
  buttons.forEach((b,j)=>j===i?b.setAttribute('aria-current','date'):b.removeAttribute('aria-current'))
  if(location.hash!=='#'+day) history.replaceState(null,'','#'+day)
  repaint()
}
function repaint(){
  const density=Math.min(2,devicePixelRatio)
  rock.width=wall.width=Math.round(wall.clientWidth*density)
  rock.height=wall.height=Math.round(wall.clientHeight*density)
  CaveArt.paint(rock,day)
  draw(performance.now())
}
// An independent light-sensitive surface under the moving lamp.
const cols=17, rows=9, loads=new Float64Array(cols*rows)
const grid=Array.from(loads,(_,i)=>({x:(i%cols)*.32,y:Math.floor(i/cols)*.32,z:0}))
let exposure=0, warmth=null
function illuminate(){
  for(let i=0;i<loads.length;i++){
    const dx=(i%cols)/(cols-1)-light.x,dy=Math.floor(i/cols)/(rows-1)-light.y
    loads[i]=Math.exp(-90*dx*dx-28*dy*dy)
  }
  warmth=HyperBench.sites(wall,loads,()=>grid)
}
function afterglow(w,h){
  if(!warmth)return
  ctx.save()
  ctx.globalCompositeOperation='screen'
  ctx.scale(w/(cols-1),h/(rows-1))
  for(let i=0;i<warmth.length;i++){
    if(warmth[i]<.0002)continue
    const x=i%cols,y=Math.floor(i/cols)
    const glow=ctx.createRadialGradient(x,y,0,x,y,1.65)
    glow.addColorStop(0,'rgba(255,154,56,'+warmth[i]*7+')')
    glow.addColorStop(1,'rgba(255,154,56,0)')
    ctx.fillStyle=glow
    ctx.fillRect(x-1.65,y-1.65,3.3,3.3)
  }
  ctx.restore()
}
$('[data-material]').addEventListener('materialclear',()=>{
  warmth=null
  exposure=0
  if(paused)draw(performance.now())
})
function draw(now){
  cancelAnimationFrame(frame)
  const dt=Math.max(0,Math.min(.06,(now-last)/1000))
  last=now
  const w=wall.width,h=wall.height
  const t=paused?0:now/1000
  ctx.drawImage(rock,0,0)
  if(!paused){
    exposure+=dt
    while(exposure>=.02){illuminate();exposure-=.02}
  }
  afterglow(w,h)
  const radius=Math.max(h*.97,w*.48)*(1+.012*Math.sin(5*t))
  const glow=ctx.createRadialGradient(w*light.x,h*light.y,0,w*light.x,h*light.y,radius)
  glow.addColorStop(0,'#ffda8544')
  glow.addColorStop(.38,'#9b480510')
  glow.addColorStop(.8,'#2b10097a')
  glow.addColorStop(1,'#180b07bd')
  ctx.fillStyle=glow
  ctx.fillRect(0,0,w,h)
  const step=1-Math.exp(-dt*3.6)
  if(!paused){
    moth.x+=(light.x+.04*Math.cos(t*2.7)-moth.x)*step
    moth.y+=(light.y+.085*Math.sin(t*4)-moth.y)*step
  }
  ctx.save()
  ctx.translate(moth.x*w,moth.y*h)
  const k=Math.min(h/360,w/565)
  ctx.scale(k,k)
  ctx.rotate(-.5+.25*Math.sin(t*3))
  for(const s of [-1,1]){
    ctx.save()
    ctx.scale(s*(.75+.23*Math.sin(t*22)),1)
    const wing=[[0,-3],[17,-19],[37,-22],[33,-7],[21,3],[24,14],[14,18],[0,6]]
    ctx.fillStyle='#ffe0a2'
    ctx.beginPath()
    for(const [x,y] of wing)ctx.lineTo(x,y)
    ctx.fill()
    pen.hatchPoly(wing,{gap:4,a:.4})
    pen.nervous([...wing,wing[0]],{w:2})
    pen.knot(25,-12,3)
    pen.nervous([[0,-8],[4,-18],[11,-23]])
    ctx.restore()
  }
  pen.tube([[0,-10],[0,1],[0,15]],[4,4,1],{fill:'#361b0c'})
  ctx.restore()
  if(!paused)frame=requestAnimationFrame(draw)
}
function aim(x,y){
  light.x=Math.max(.06,Math.min(.94,x))
  light.y=Math.max(.12,Math.min(.88,y))
  if(paused){illuminate();Object.assign(moth,light);draw(performance.now())}
}
function point(e){
  const r=wall.getBoundingClientRect()
  aim((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height)
}
wall.onpointerdown=point
wall.onpointermove=e=>{if(e.buttons)point(e)}
wall.onkeydown=e=>{
  const dir={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key]
  if(!dir)return
  e.preventDefault()
  aim(light.x+dir[0]*.1,light.y+dir[1]*.1)
}
function motion(){ $('#still').textContent=paused?'Fly':'Pause' }
$('#still').onclick=()=>{paused=!paused;motion();draw(performance.now())}
function fromLink(){
  const i=stops.findIndex(([date])=>location.hash==='#'+date)
  select(i<0?4:i)
}
motion()
fromLink()
addEventListener('hashchange',fromLink)
new ResizeObserver(repaint).observe(wall)
