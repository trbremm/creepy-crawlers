// A paid seam is a signed contact from one displacement or velocity site
// to one receptor on a second piece of Voice tissue. No history tape.
import {tissue} from './voice.mjs'

const zeros=n=>new Float64Array(n)
const range=n=>Array.from({length:n},(_,i)=>i)
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)

// Invert the occupied principal block of a positive definite Gram matrix.
function inverse(G,ids){
  const n=ids.length
  const rows=ids.map((i,k)=>Float64Array.from([...ids.map(j=>G[i][j]),
    ...range(n).map(j=>+(j===k))]))
  for(let i=0;i<n;i++){
    const p=rows[i][i]
    if(!(p>0))throw Error("singular contact fit")
    for(let k=i;k<2*n;k++)rows[i][k]/=p
    for(let j=0;j<n;j++)if(j!==i){
      const a=rows[j][i]
      for(let k=i;k<2*n;k++)rows[j][k]-=a*rows[i][k]
    }
  }
  return rows.map(row=>row.slice(n))
}

// At an experience boundary, compare the residual improvement of each
// vacant contact with its rent, and the cost of losing each occupied one.
// Schur complements include refitting the other active contacts.
export function settle(G,b,old,rent,mode){
  const ids=mode==="dense"?range(b.length):old.map(e=>e.source)
  const changes=[]
  for(let step=0;step<4*b.length;step++){
    const inv=inverse(G,ids), rhs=ids.map(i=>b[i])
    const w=inv.map(row=>dot(row,rhs))
    let best=0, add=-1, drop=-1
    if(mode==="live" || mode==="prune"){
      for(let j=0;j<ids.length;j++){
        const gain=rent-w[j]**2/inv[j][j]
        if(gain>best){best=gain;drop=j}
      }
    }
    if(mode==="live" || mode==="retain"){
      const occupied=new Set(ids)
      for(let i=0;i<b.length;i++)if(!occupied.has(i)){
        const c=ids.map(j=>G[i][j])
        const denom=G[i][i]-dot(c,inv.map(r=>dot(r,c)))
        const gain=(b[i]-dot(c,w))**2/denom-rent
        if(gain>best){best=gain;add=i;drop=-1}
      }
    }
    if(best<1e-10)return {links:ids.map((source,j)=>({source,weight:w[j]})),changes}
    if(drop>=0)changes.push({remove:ids.splice(drop,1)[0],gain:best})
    else{ids.push(add);changes.push({add,gain:best})}
  }
  throw Error("unsettled contact competition")
}

export function contactMaterial(board){
  const brain={...board.brain}
  if(brain.precision){
    // Local leaky traces. Opposing extensions leave the pair sum fixed.
    brain.contact=(d,old,request,k)=>{
      if(!request && d===0)return old
      const [write,read]=brain.rates[brain.edges[k][0]%27]
      const q=brain.precision
      // Recover integer levels before updating. Complementary contacts
      // must round half-levels in opposite directions, even at read=.5.
      const level=Math.round((2*old-1)*q)
      const next=request?read*level:write*level+(1-write)*q*d*Math.sqrt(27)
      return (1+Math.sign(next)*Math.round(Math.min(q,Math.abs(next)))/q)/2
    }
  }
  return brain
}

export function develop(board,saved){
  const {gene,motor}=board
  if(gene.strip)throw Error("use the selective strip")
  const brain=contactMaterial(board)
  const n=2*brain.shape.reduce((a,b)=>a*b)
  const taps=[0,12,24]
  function neutral(){
    if(!brain.precision)return undefined
    return {x:Array(81).fill(0),v:Array(81).fill(0),load:brain.edges.map(e=>e[3] ? .5 : 0)}
  }
  let field=tissue(brain,saved?.field??neutral()), links=structuredClone(saved?.links??range(gene.ports).map(()=>[]))
  const voice=tissue(motor)
  if(saved && JSON.stringify(saved.gene)!==JSON.stringify(gene))throw Error("wrong founder")
  if(links.length!==gene.ports || links.some(row=>!Array.isArray(row)||
    new Set(row.map(e=>e.source)).size!==row.length||row.some(({source,weight})=>
      !Number.isInteger(source)||source<0||source>=n||!Number.isFinite(weight))))throw Error("bad seam")
  let pending,stats
  let protect=saved?.protect
  if(protect!==undefined && (!gene.parallel || typeof protect!=="boolean"))
    throw Error("bad read gate")
  if(saved?.practice){
    const {G,B,count}=saved.practice
    const matrix=(a,height)=>{
      if(!Array.isArray(a)||a.length!==height||a.some(row=>!Array.isArray(row)||
         row.length!==n||!row.every(Number.isFinite)))throw Error("bad practice state")
      return a.map(row=>Float64Array.from(row))
    }
    if(!Number.isInteger(count)||count<1||count>=gene.interval)throw Error("bad practice count")
    stats={G:matrix(G,n),B:matrix(B,gene.ports),count}
  }
  function reset(){
    field=tissue(brain,neutral())
    pending=undefined
  }
  function observe(symbol){
    if(!Number.isInteger(symbol)||symbol<0||symbol>7)throw Error("bad sensory symbol")
    pending=undefined
    if(brain.precision){
      const s=field.save()
      brain.face.forEach(([i,sign],j)=>{s.x[27+i]=sign*((symbol>>(j%3))&1?1:-1)/Math.sqrt(27)})
      field=tissue(brain,s)
      field.step({})
      interrupt(false)
      return
    }
    if(brain.spread){
      const state=field.save()
      brain.spread.forEach(([i,sign],j)=>{state.v[i]+=sign*((symbol>>(j%3))&1?1:-1)/9})
      field=tissue(brain,state)
      field.step({})
    }else if(gene.mixed?.projection==="bits"){
      // Same total squared impulse as the original one-of-eight receptor.
      const state=field.save()
      for(let j=0;j<3;j++)state.v[brain.inputs[j]]+=((symbol>>j)&1?1:-1)/Math.sqrt(3)
      field=tissue(brain,state)
      field.step({})
    }else field.step({message:[symbol]})
    for(let i=1;i<gene.dwell;i++)field.step({})
  }
  function wait(){
    pending=undefined
    field.step({})
  }
  function recall(cut=false,hold=false,erode=false){
    if(brain.precision)interrupt()
    field.step({},{split:gene.switch===true,request:true,hold:hold || (!!gene.parallel && protect===true && !erode)})
    const {x,v}=field.save()
    pending=x.concat(v)
    if(brain.precision)interrupt(false)
    const drive=links.map(row=>cut?0:row.reduce((s,e)=>s+pending[e.source]*e.weight,0))
    // Independent motor triples read the same isolated response.
    const wave=[]
    for(let i=0;i<drive.length;i+=3)
      wave.push(...voice.pulse(taps,drive.slice(i,i+3),taps.map(j=>j+25)))
    return wave.map(y=>Math.abs(y)<1e-9?null:+(y>0))
  }
  function feedback(label,control={}){
    if(!pending||label.length!==gene.ports||label.some(y=>y!==0&&y!==1))throw Error("bad feedback")
    stats??={G:range(n).map(()=>zeros(n)),B:range(gene.ports).map(()=>zeros(n)),count:0}
    const {G,B}=stats
    for(let i=0;i<n;i++){
      for(let j=0;j<n;j++)G[i][j]+=pending[i]*pending[j]
      for(let k=0;k<B.length;k++)B[k][i]+=pending[i]*(2*label[k]-1)
    }
    stats.count++
    pending=undefined
    if(stats.count===gene.interval)return adapt(control.price,control.mode)
  }
  function adapt(price=1,mode="live"){
    if(!stats||!Number.isFinite(price)||price<0||
       !["live","retain","fixed","dense","prune"].includes(mode))throw Error("bad adaptation")
    const {G,B,count}=stats
    for(let i=0;i<n;i++)G[i][i]+=gene.ridge*count
    const fit=B.map((b,k)=>settle(G,b,links[k],price*gene.rate*count,mode))
    links=fit.map(f=>f.links)
    stats=undefined
    return fit.map(f=>({size:f.links.length,changes:f.changes}))
  }
  function save(){
    const state={gene,field:field.save(),links:structuredClone(links)}
    if(protect!==undefined)state.protect=protect
    if(stats)state.practice={count:stats.count,G:stats.G.map(row=>Array.from(row)),
                            B:stats.B.map(row=>Array.from(row))}
    return state
  }
  // Examiner intervention. Keep contact state, replace waves by one
  // identical displacement across every candidate spring.
  function interrupt(probe=true){
    if(!brain.contact)throw Error('missing contact plane')
    const s=field.save()
    s.x.fill(0)
    s.v.fill(0)
    if(probe){
      if(brain.precision)s.x.fill(gene.contact.probe,27,54)
      else for(const [a,, ,middle] of brain.edges)if(middle)s.x[a]=gene.contact.probe
    }
    field=tissue(brain,s)
  }
  // Practice only. Score the consequence on a later common probe.
  // Never inspect the trace, restore contacts or keep a trial at exam.
  function schoolGate(lessons){
    if(!gene.parallel || stats || !lessons.length)throw Error("bad gate school")
    const errors=[0,0]
    protect=false
    for(const {stream,label} of lessons){
      if(label.length!==gene.ports || label.some(v=>v!==0 && v!==1))
        throw Error("bad gate label")
      for(const option of [0,1]){
        reset()
        stream.forEach(observe)
        protect=!!option
        recall()
        const next=recall(false,true)
        errors[option]+=next.filter((v,i)=>v!==label[i]).length
      }
    }
    reset()
    protect=errors[1]<errors[0]
    return errors
  }
  return {reset,observe,wait,recall,feedback,save,interrupt,schoolGate}
}
