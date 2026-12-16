// Shared overdamped radial spring model. Lengths in resting radii, time in ticks.
const Tide = (() => {
  const N=12, C=24, tau=2*Math.PI, angles=Array.from({length:N},(_,i)=>tau*i/N)
  const cos=angles.map(Math.cos), sin=angles.map(Math.sin)
  const vec=n=>new Float64Array(n), clip=(x,l=0,h=1)=>Math.max(l,Math.min(x,h))
  function random(seed){
    let x=seed>>>0
    return ()=>{ x=(Math.imul(x,1664525)+1013904223)>>>0; return x/4294967296 }
  }
  function founder(r){
    return {gain:3+7*r(), relay:2*r(), lag:r(), threshold:.05+.45*r(),
      cells:Array.from({length:C},()=>({x:N*r(), sense:r()<.5?1:-1,
        sign:r()<.75?1:-1, motor:r()<.55}))}
  }
  function child(g,r){
    const shift=(v,s,l,h)=>clip(v+s*(2*r()-1),l,h)
    return {gain:shift(g.gain,1,0,16),relay:shift(g.relay,.25,0,3),
      lag:shift(g.lag,.12,0,1),threshold:shift(g.threshold,.08,0,1),
      cells:g.cells.map(c=>({x:(c.x+N+.16*(r()-.5))%N,
        sense:r()<.025?-c.sense:c.sense,sign:r()<.025?-c.sign:c.sign,
        motor:r()<.025?!c.motor:c.motor}))}
  }
  function birth(g,seed,mode='learn'){
    const r=random(seed), noise=random(seed^0xb7e12)
    const cells=g.cells.map((c,i)=>{
      const dist=b=>Math.min(Math.abs(c.x-b.x),N-Math.abs(c.x-b.x))
      const links=g.cells.map((b,j)=>({j,d:dist(b),score:0,lot:noise()}))
        .filter(e=>e.j!==i).sort((a,b)=>a.d-b.d).slice(0,6)
      const p=Math.floor(c.x)
      return {...c,p,q:(p+1)%N,f:c.x-p,links}
    })
    return {g,cells,mode,t:0,x:0,y:0,phase:tau*r(),speed:.07+.06*r(),
      wave:1.5+1.5*r(),freq:.14+.19*r(),a:vec(C),next:vec(C),u:vec(N),
      muscle:vec(N),weight:vec(N),force:vec(N),energy:0,damage:0,base:0,
      health:12,contacts:0,effort:0}
  }
  // Opposing banks have fixed smooth bumps. Positive y points down the page.
  function bank(x,s,b){
    return s*(1.22+.24*Math.cos(2.4*x+s*b.phase)+.13*Math.sin(4*x+s))
  }
  function step(b,flow=1,poke=-1,drive=null){
    const {cells,g,t,a,next,u,muscle,weight,force}=b
    // Radial patch load, scaled to the skin's displacement limit.
    const recoil=globalThis.HyperBench?.bank(b, u.map(x=>x/.8))
    // Each receptor samples only the displacement of its two adjacent patches.
    for(let i=0;i<C;i++){
      const c=cells[i]
      let input=0
      for(const e of c.links) input+=cells[e.j].sign*a[e.j]
      const strain=u[c.p]*(1-c.f)+u[c.q]*c.f
      const depol=g.gain*c.sense*strain-g.threshold+
        (b.mode==='cut'?0:g.relay*input/c.links.length)
      next[i]=.45*a[i]+.55*clip(depol)
    }
    muscle.fill(0); weight.fill(0)
    let activity=0
    for(let i=0;i<C;i++){
      const c=cells[i]
      activity+=next[i]
      if(t<48 && b.mode!=='intact'){
        for(const e of c.links) e.score+=next[i]*(g.lag*a[e.j]+(1-g.lag)*next[e.j])
        if(t===23 || t===47){
          c.links.sort((v,w)=>(b.mode==='shuffle'?0:w.score-v.score)||w.lot-v.lot)
          c.links.length=t===23?4:2
        }
      }
      if(c.motor){
        muscle[c.p]+=next[i]*(1-c.f); muscle[c.q]+=next[i]*c.f
        weight[c.p]+=1-c.f; weight[c.q]+=c.f
      }
    }
    b.a=next; b.next=a
    let effort=0, push=0, hits=0
    for(let i=0;i<N;i++){
      muscle[i]=drive?drive[i]:b.mode==='passive'?0:muscle[i]/Math.max(1,weight[i])
      effort+=muscle[i]
      const x=b.x+(1+u[i])*cos[i], y=b.y+(1+u[i])*sin[i]
      const wall=Math.max(0,bank(x,-1,b)-y)-Math.max(0,y-bank(x,1,b))
      push+=wall
      if(wall) hits++
      // Travelling transverse flow relative to the centre, projected onto skin.
      const current=.088*flow*Math.sin(b.wave*(x-b.x)+b.phase-b.freq*t)
      force[i]=.024*(recoil?.[i]??0)+current*sin[i]+.4*wall*sin[i]-.24*(u[i]+.35*muscle[i])+
        .13*(u[(i+1)%N]+u[(i+N-1)%N]-2*u[i])-(i===poke?.12:0)
      if(b.pressure) force[i]-=b.pressure[i]
    }
    b.x+=flow*b.speed
    b.y+=.045*flow*Math.cos(b.phase-.085*t)+.18*push
    let trauma=0
    for(let i=0;i<N;i++){
      u[i]=clip(u[i]+force[i],-.8,.8)
      trauma+=Math.max(0,Math.abs(u[i])-.17)**2
    }
    b.contacts+=Number(hits>0)
    b.effort+=effort/N
    b.damage+=2*trauma/N
    b.energy+=.13*effort/N+.035*activity/C+.002*cells[0].links.length
    b.base+=.045
    b.health=12-b.base-b.energy-b.damage
    b.t++
    return b
  }
  function breed(seed,gen,arm,pop,scores){
    const r=random(80317*seed+gen*99571)
    const parents=pop.map((g,i)=>({g,v:scores[i],tie:r()}))
    if(arm!=='drift') parents.sort((a,b)=>b.v-a.v||b.tie-a.tie)
    return pop.map(()=>child(parents[Math.floor(r()*(arm==='drift'?20:5))].g,r))
  }
  return {birth,step,breed,founder,child,random,bank,cos,sin,N,C}
})()
if(typeof module!=='undefined') module.exports=Tide
