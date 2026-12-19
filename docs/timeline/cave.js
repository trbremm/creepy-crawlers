// ISO date, painting, title, story, destination, invitation, consequence, journal suffix.
const stops=[
  ["2026-11-30", 0, "A ship comes apart", "A tiny spaceship in the Game of Life kept running into itself. The far edge of its practice board was only six cells away. On a larger board all 352 patterns behaved as expected. Twenty-four had failed before.", "volume/", "Explore the volumes", "How much could a brain get right just by copying? On boards of motionless shapes, everything.", ""],
  ["2026-12-01", 1, "One rule, many legs", "A crawler began with each leg on its own clock. Four of six runs settled into alternating steps. In the other two, every foot left the ground together.", "notes/#legs", "Meet the walkers", "The Life experiments overturned an early guess. The brains struggled in a crowd even when they had seen the same neighbour counts before.", ""],
  ["2026-12-02", 2, "A dot borrows legs", "We taught a dot to steer around obstacles. Then we gave its brain to a walker. In three training runs the same steering worked on legs without another lesson.", "critters/", "Follow the walkers", "Touch was harder. The first six attempts to teach a creature to use its feelers all failed.", ""],
  ["2026-12-03", 3, "The open side", "A crawler saw which end of a wall was open. Could it remember when the clue disappeared? Nine out of nine memory parts carried the answer from school into the wall world without retraining.", "notes/#memory", "Visit the memory school", "With memory switched off, the answers fell back to about half right. That made a lucky turn a much less convincing explanation.", ""],
  ["2026-12-04", 4, "A second into the future", "Where will the tip of an arm be a second from now? Across three training runs, the prediction for an eight-segment tentacle came within seven to eight centimetres.", "tentacle/", "Move the tentacle", "Other parts resisted sharing. When signals going up and down used the same spine, all 24 attempts to train it failed.", ""],
  ["2026-12-05", 5, "The cost of a memory", "What if every flicker of activity cost food? All 27 little memory networks kept their answers. They cut the number of times their cells fired by 23 to 55 percent.", "schools/", "Visit the schools", "The same week, lessons in predicting speed and acceleration failed. Holding a clue and carrying it into the future were different problems.", ""],
  ["2026-12-06", 6, "Learning on the move", "A learning rule trained away from the animal still worked once it was inside the moving bug. Now a change in the brain could change what the body would sense next.", "critters/", "Visit the bug", "A lesson about routes had a boundary. Three trained rules matched the hand-built version near familiar inputs, then lost their balance farther away.", ""],
  ["2026-12-07", 7, "The loop with a twist", "A carry had to travel from the last digit back to the first and change sides on the way. A seam in the loop gave it that twist. All six runs got the sums exactly right out to 128 bits.", "volume/seams.html", "Try a seam", "Leave the ends open and only about four sums in ten came out exactly right. The way the ends met mattered.", ""],
  ["2026-12-08", 8, "An arm meets itself", "An arm could curl straight through its own flesh. We let each segment feel the others. Across sixteen games the crossings disappeared and the animal ate just as much.", "tentacle/", "Curl the arm", "A shorter chase helped too. When the arm ignored food just beyond reach, it ate more in the same two minutes.", ""],
  ["2026-12-09", 9, "A spider in the gaps", "Where should the spider lay its next thread? Two nearly equal gaps could light up together. The spider aimed between them and the threads bunched up. All eight learned parts missed the target, so the web spinner kept its hand-written rule.", "spider/", "Watch the web spinner", "Two good options can make a very bad average. The empty space between the gaps taught us to look at the choice itself.", ""],
  ["2026-12-10", 10, "Did my foot move?", "A reflex could send the same order twice. Giving it a reply from the moving part prevented duplicate actions in all 72 trials where every reply arrived.", "memory/#reflex-confirmation", "Follow the reply", "Lose a reply and the animal could wait forever. The fix traded one failure for another.", ""],
  ["2026-12-11", 11, "Before the first roll", "We sent the same approach to two fresh copies of the rolling robot’s controller. All 200 commands agreed. The computer could find neither robot in the room.", "sphero/impacts.html#hardware", "Inspect the recordings", "We could now repeat a recording. Whether a real ball would turn in time was still an open question.", ""],
  ["2026-12-12", 12, "A gentler grip", "When the tentacle strained, we let its grip soften. It still delivered all twelve nearby catches. At a distance, early slips rose from two to six in twelve tries. Neither grip brought a distant catch home.", "tentacle/", "Try the tentacle", "Close catches and distant catches told different stories. Watch where the tip makes contact before judging the grip.", ""],
  ["2026-12-13", 13, "A head that keeps time", "A grasshopper rocks its head to see what is close. An outside clock used to tell it when to sway. Now a pulse travelling round a ring both moves the head and tells the eye which way it is going.", "hopper/#ring", "Watch the sway", "One loop did two jobs. The timing came from connecting ten slices through a half turn, an idea we had tried with addition.", ""],
  ["2026-12-14", 14, "The hidden crossing", "Two twists bring you back to your starting side. A straight path does too. Flip the signal halfway and they still agree. Force it to zero there instead, and the second twist gives the game away.", "volume/relations.html", "Find the twists", "A keeper faced a similar puzzle. Learning whether its door choice had failed gave it enough information to recover the right door in all 512 two-turn trials.", ""],
  ["2026-12-15", 15, "Two childhoods, one body", "A simulated ball met a shadow just as it braked. Pairing those experiences raised escapes from 2 to 52 in 128 encounters. The same starting instructions could lead to different reactions.", "frankenbolt/shadow.html", "Enter the shadow school", "Timing mattered. When the darkness lasted through the brake, the effect disappeared.", "-receiver"],
  ["2026-12-16", 16, "A dent that survives silence", "A push changed how the ball’s brain responded to movement. Across 24 histories, ten minutes of quiet erased nothing. A push across the old direction changed some of the marks every time.", "frankenbolt/dents.html", "Press on a seam", "A mark can outlast the event that made it. The next question was whether the animal could still read it when it mattered.", "-dents"],
  ["2026-12-17", 17, "Back to nine cells", "We returned to the starting puzzle. With all 512 examples, three readers learned the HighLife rule exactly. Hide 128 examples and they missed between 53 and 57 each.", "argiope/2026-12-17-2110-highlife-from-nine-raw-cells-through-a-live.html", "Open the patch experiment", "Swapping neighbours filled in most missing answers. But one hidden exception could fool every swap that looked safe.", "-zeta"],
  ["2026-12-18", 18, "When a familiar answer fails", "Seebug knew an answer that used to work. After the world changed, clearing some of its old confidence helped one reader recover five more answers out of 48.", "argiope/seebug-truth.html", "Challenge Seebug", "Another reader fell from 48 correct to 35 with the same change. The team kept the old default.", "-seebug-truth"],
  ["2026-12-19", 19, "A second way through", "Could we still follow the trail from a remembered touch to a second look if one link disappeared? In the full library, all 214 studies stayed connected. A smaller map revealed the missing bridge.", "argiope/seebug-arbitration.html", "Compare the second looks", "This was a test of the library. It did not teach the bug a new skill. The route back to the earlier experiments is part of the record too.", "-cave"]
]
const related={
 "6": [
  [
   "How a memory fades",
   "volume/lattice.html"
  ]
 ],
 "7": [
  [
   "Build a loop",
   "volume/"
  ]
 ],
 "8": [
  [
   "The eye and the crossing",
   "vision/#chiasm"
  ],
  [
   "A bench for parts",
   "catalog/#bench"
  ]
 ],
 "9": [
  [
   "A fly takes wing",
   "fly/"
  ],
  [
   "Antennas that scan",
   "antennae/"
  ]
 ],
 "10": [
  [
   "When forgetting helps a fit",
   "method/#curve-fit"
  ]
 ],
 "11": [
  [
   "The energy budget",
   "energy/#volume-budget"
  ],
  [
   "An arm feels itself",
   "tentacle/lab.html#self-touch-training"
  ]
 ],
 "12": [
  [
   "BOLT listens twice",
   "bolt/listen-twice.html"
  ],
  [
   "A field leg at different densities",
   "density/#bug"
  ]
 ],
 "13": [
  [
   "What a genome passes on",
   "volume/inheritance.html"
  ],
  [
   "Growing a body",
   "bodygen/"
  ],
  [
   "Frankenbolt begins",
   "frankenbolt/"
  ]
 ],
 "14": [
  [
   "The keeper learns from a miss",
   "babel/keeper.html"
  ],
  [
   "A clock that listens",
   "frankenbolt/compiled.html"
  ]
 ],
 "15": [
  [
   "Frankenbolt’s first molt",
   "frankenbolt/molt.html"
  ],
  [
   "How the hive connects",
   "volume/hive.html"
  ]
 ],
 "16": [
  [
   "A steady gain beats the chorus",
   "volume/chorus.html"
  ],
  [
   "Aster and the memory of a push",
   "frankenbolt/dents.html"
  ],
  [
   "The fly loses its rhythm",
   "fly/rhythm.html"
  ]
 ],
 "17": [
  ["Mendel asks Cajal for help", "journal/#mendel-school"],
  [
   "A flash before the first roll",
   "volume/arrow.html"
  ],
  [
   "HighLife learns a swap",
   "argiope/2026-12-17-2113-can-highlife-infer-which-sensors-can-trade.html"
  ]
 ],
 "18": [
  [
   "Pandora learns to find a prior control",
   "argiope/2026-12-18-1207-hive-work-teaches-pandora-through-shared.html"
  ],
  [
   "Argiope opens the library",
   "journal/#d2026-12-18-argiope-home"
  ],
  [
   "Aurora remembers a roll",
   "frankenbolt/#aurora"
  ],
  [
   "A question turns a walking bug",
   "argiope/bug-consequence.html"
  ]
 ],
 "19": [
  [
   "How the library fits together",
   "argiope/"
  ]
 ]
}
const $=q=>document.querySelector(q)
const wall=$('canvas'), ctx=wall.getContext('2d'), pen=Pyro.kit(ctx)
const rock=document.createElement('canvas')
let day, frame, last=0, paused=matchMedia('(prefers-reduced-motion: reduce)').matches
const light={x:.64,y:.49}, moth={x:.8,y:.7}
const format=(stamp,month='long')=>new Date(stamp+'T12:00Z').toLocaleDateString('en-GB',{day:'numeric',month,year:'numeric',timeZone:'UTC'})
const rail=$('#dates')
const buttons=stops.map(([stamp,scene,title],i)=>{
  const button=document.createElement('button')
  button.textContent=format(stamp,'short').slice(0,-5)
  button.setAttribute('aria-label',format(stamp)+', '+title)
  button.title=title
  button.onclick=()=>select(i)
  button.onkeydown=e=>{
    const jump={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:stops.length-1}[e.key]
    if(jump===undefined)return
    e.preventDefault()
    select(Math.max(0,Math.min(stops.length-1,jump)),true)
  }
  rail.append(button)
  const entry=document.createElement('button')
  entry.textContent=button.textContent+'  ·  '+title
  entry.onclick=()=>{ $('#index').open=false;select(i,true);$('#stage').scrollIntoView({block:'start'}) }
  $('#entries').append(entry)
  return button
})
$('#find').oninput=e=>{
  const query=e.target.value.trim().toLowerCase()
  const items=Array.from($('#entries').children)
  items.forEach((entry,i)=>{
    entry.hidden=![...stops[i],format(stops[i][0]),...(related[stops[i][1]]||[]).flat()].join(' ').toLowerCase().includes(query)
  })
  $('#empty').hidden=items.some(entry=>!entry.hidden)
}
function select(i,focus=false){
  const [stamp,scene,title,story,url,action,after,source]=stops[i]
  day=scene
  $('time').dateTime=stamp
  $('time').textContent=format(stamp)+'   ·   '+(i+1)+' of '+stops.length
  $('h2').textContent=title
  $('#story').textContent=story
  $('#after').textContent=after
  $('#visit').href='../'+url
  $('#visit').textContent=action+' ↗'
  $('#source').href='../journal/#d'+stamp+source
  const more=$('#related')
  more.replaceChildren()
  if(related[scene]){
    const label=document.createElement('small')
    label.textContent='Alongside this work'
    more.append(label)
    for(const [text,href] of related[scene]){
      const a=document.createElement('a')
      a.href='../'+href
      a.textContent=text+' ↗'
      more.append(a)
    }
  }
  wall.setAttribute('aria-label',title+'. '+cavePlates[scene].alt+' A moth follows the light.')
  buttons.forEach((b,j)=>{
    if(i===j)b.setAttribute('aria-current','date')
    else b.removeAttribute('aria-current')
    b.tabIndex=i===j?0:-1
  })
  for(const [id,delta] of [['#prev',-1],['#next',1]]){
    const target=stops[i+delta]
    $(id).disabled=!target
    $(id).onclick=()=>select(i+delta)
  }
  if(focus)buttons[i].focus({preventScroll:true})
  rail.scrollLeft=buttons[i].offsetLeft+(buttons[i].offsetWidth-rail.clientWidth)/2
  if(location.hash!=='#'+stamp) history.replaceState(null,'','#'+stamp)
  repaint()
}
async function repaint(){
  const requested=day
  const image=await CaveArt.plate(requested)
  if(requested!==day || !wall.clientWidth || !wall.clientHeight)return
  const density=Math.min(2,devicePixelRatio)
  rock.width=wall.width=Math.round(wall.clientWidth*density)
  rock.height=wall.height=Math.round(wall.clientHeight*density)
  CaveArt.paint(rock,day,image)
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
  const key=location.hash.slice(1)
  const i=stops.findIndex(([date])=>key===date || (date.startsWith('2026-12-') && key===String(Number(date.slice(-2)))))
  select(i<0?0:i)
}
motion()
fromLink()
addEventListener('hashchange',fromLink)
new ResizeObserver(repaint).observe(wall)
