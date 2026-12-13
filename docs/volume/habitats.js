// A one-dimensional growth scaffold. Only the bud kernel creates contacts.
const Habitats=(K=>{
  const {PI,sin,cos,min,max,abs,hypot}=Math
  const clamp=x=>max(0,min(1,x))
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
  const mix=(a,b,x,y)=>[x*a[0]+y*b[0],x*a[1]+y*b[1],x*a[2]+y*b[2]]
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
  function grow(g,n,mode='live',rnd=Math.random){
    const dna={...g,step:1,fork:0,sweep:0,sibling:0,hunger:0}
    const cells=[K.cell(dna,0,-1,0,0,0,g.phase,2)]
    while(cells.length<12) {
      if(!K.bud(dna,cells.at(-1),cells,cells.length))throw Error('growth stalled')
      cells.at(-1).e=2
    }
    const roles=cells.map(c=>g.uniform?'U':'RIM'[Math.floor(3*((c.phase/(2*PI)%1+1)%1))])
    function shuffle(a){
      for(let i=a.length-1;i>0;i--){
        const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]
      }
      return a
    }
    const scale=mode==='shared'?roles.filter(r=>r==='R').length/cells.length:1
    if(mode==='shared')roles.fill('U')
    if(mode==='permute')shuffle(roles)
    const randomLoss=mode.startsWith('random')?roles.filter(r=>r===mode.slice(-1)).length:0
    const lost=new Set(randomLoss?shuffle(cells.map(c=>c.id)).slice(0,randomLoss):[])
    const weights=new Array(n).fill(0)
    for(const c of cells){
      c.role=roles[c.id];c.patch=Math.floor(c.x*n/12)
      c.dead=lost.has(c.id)||mode===c.role
      c.read='RU'.includes(c.role)
      c.write='MU'.includes(c.role)
      c.fatigue=0
      if(c.write)weights[c.patch]++
    }
    function step(inputs){
      const out=new Array(n).fill(0)
      for(const c of cells){
        let sum=0
        if(c.role!=='R' && mode!=='cut'){
          for(const src of c.incoming){
            if(mode==='indirect' && src.role==='R' && c.role==='M')continue
            if(src.role!=='M')sum+=src.signal
          }
        }
        const field=sum/max(1,c.incoming.length)
        const local=c.read&&mode!=='blind'?inputs[c.patch]*scale:0
        const rise=clamp(g.gain*local+g.relay*field-g.threshold-c.fatigue)
        c.next=c.dead?0:g.hold*c.signal+(1-g.hold)*rise
        c.fatigue=.8*c.fatigue+g.adapt*c.next
        if(c.write && mode!=='motor')out[c.patch]+=c.next/weights[c.patch]
      }
      for(const c of cells)c.signal=c.next
      return out
    }
    return {cells,step}
  }
  function create(g,kind,mode='live',roll=0,rnd){
    const polyp=kind==='polyp', net=grow(g,polyp?3:2,mode,rnd)
    const b={net,kind,t:0,h:[1,0,0],side:[0,cos(roll),sin(roll)],xyz:[0,0,0],
      length:[1,1,1],input:[],drive:[],sites:[.5,1.5,2.5]}
    // A probe is fixed in world coordinates. Shortening moves tissue away.
    b.step=(cue,strength=1)=>{
      if(polyp){
        b.input=b.sites.map(y=>cue==null?0:strength*clamp(1-abs(y-cue)/.68))
        b.drive=net.step(b.input)
        const l=b.length
        b.length=l.map((v,i)=>v+.23*(1-v)-.22*b.drive[i]*(v-.22)
          +.08*((l[i-1]??v)+(l[i+1]??v)-2*v))
        let y=0
        b.sites=b.length.map(v=>{y+=v;return y-v/2})
      }else{
        // A shaded patch sees only its local irradiance. Differential thrust
        // bends the axis towards the slower side as the body rolls.
        const q=cue?dot(b.side,cue)*strength:0
        b.input=[max(0,q),max(0,-q)]
        if(mode==='swap')b.input.reverse()
        b.drive=net.step(b.input)
        const turn=.24*(b.drive[0]-b.drive[1])
        const old=b.h
        b.h=mix(old,b.side,cos(turn),sin(turn))
        const rotated=mix(b.side,old,cos(turn),-sin(turn))
        b.side=mix(rotated,cross(b.h,rotated),cos(.36),sin(.36))
        // Keep the frame orthonormal during long interactive swims.
        if(b.t%100===99){
          b.h=b.h.map(v=>v/hypot(...b.h))
          b.side=mix(b.side,b.h,1,-dot(b.side,b.h))
          b.side=b.side.map(v=>v/hypot(...b.side))
        }
        b.xyz=mix(b.xyz,b.h,1,1-.28*(b.drive[0]+b.drive[1]))
        b.xyz=mix(b.xyz,b.side,1,.22)
      }
      b.t++
      return b
    }
    return b
  }
  return {create,grow,dot}
})(typeof module==='object'?require('../../volumes/genome_buds.cjs'):BodyKernel)
if(typeof module==='object')module.exports=Habitats
