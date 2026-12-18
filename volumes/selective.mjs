// A tile grows three local pulse positions. The output organ is shared.
import {tissue} from "./voice.mjs"
import {contactMaterial,settle} from "./return_seams.mjs"

const range=n=>Array.from({length:n},(_,i)=>i)
const zeros=n=>Array(n).fill(0)
const row=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite)

export function selective(board,saved){
  const {gene,motor}=board
  const g=contactMaterial(board), {width,strides}=gene.strip
  const voice=tissue(motor), taps=[0,12,24]
  const axial=g.edges.flatMap(([a,b,axis],i)=>axis?[i]:[])
  const unit=Array(27).fill(1)
  let reader=saved?.reader, tiles=[], cells=[], rail
  if(saved){
    if(JSON.stringify(saved.gene)!==JSON.stringify(gene) ||
       !row(reader?.hop,2) || reader.hop.some(h=>!strides.includes(h)) ||
       !Array.isArray(reader.probes)||reader.probes.length!==width||
       !reader.probes.every(v=>row(v,27))||typeof reader.protect!=="boolean")
      throw Error("invalid selective pupil")
    reader=structuredClone(reader)
  }
  function reset(){tiles=[];cells=[];rail=undefined}
  function grow(){
    const tile={strength:Array(27).fill(.5),size:0}
    tiles.push(tile)
    return tile
  }
  function extend(tile){
    // Grow one receiver and reconnect only the open tile.
    cells.length-=tile.size
    tile.size++
    for(let i=tile.size-1;i>=0;i--)cells.push({tile,phase:i})
    rail=undefined
  }
  if(saved){
    if(!Array.isArray(saved.tiles))throw Error("bad strip")
    for(const [j,{size,strength}] of saved.tiles.entries()){
      if(!Number.isInteger(size)||size<0||size>width||
         (j<saved.tiles.length-1 ? size!==width : size===width)||
         !row(strength,27)||strength.some(w=>w<0||w>1||
           Math.abs((2*w-1)*g.precision-Math.round((2*w-1)*g.precision))>1e-8))
        throw Error("invalid tile")
      const tile=grow()
      tile.strength=strength.slice()
      for(let k=0;k<size;k++)extend(tile)
    }
  }
  function pulse(tile,drive,request,hold){
    const s={x:zeros(81),v:zeros(81),load:zeros(g.edges.length)}
    for(const k of axial){
      const a=g.edges[k][0], w=tile.strength[a%27]
      s.load[k]=a<27?w:1-w
    }
    g.face.forEach(([i],j)=>{s.x[27+i]=drive[j]})
    const t=tissue(g,s)
    t.step({},{request,hold})
    const {x,load}=t.save()
    if(!hold)for(const k of axial){
      const a=g.edges[k][0]
      if(a<27)tile.strength[a]=load[k]
    }
    // Only the complementary springs persist. The wave lives for one step.
    return g.face.map(([i])=>x[i]-x[54+i])
  }
  function observe(symbol){
    if(!Number.isInteger(symbol)||symbol<0||symbol>7)throw Error("bad observation")
    const first=!tiles.length
    const tile=first?grow():tiles.at(-1)
    const drive=g.face.map(([,sign],j)=>sign*((symbol>>(j%3))&1?1:-1)/Math.sqrt(27))
    pulse(tile,drive,false,false)
    if(first)return
    extend(tile)
    // The boundary observation excites the new material too. No replay buffer.
    if(tile.size===width)pulse(grow(),drive,false,false)
  }
  function launch(){
    const n=cells.length
    if(!n)return
    // Free newest end. Site zero detects escape past the oldest.
    // The isolated last site gives the escape sensor a quiet reference.
    rail??={...gene.strip.rail,shape:[n+2,1,1],ports:[[0,n+1]],
            edges:range(n).map(i=>[i,i+1,1,1])}
    const x=zeros(n+2)
    x[n]=1
    return tissue(rail,{x,v:zeros(n+2),load:zeros(n)})
  }
  function route(cue,hop,cut=false){
    const packet=launch()
    if(!packet)return
    for(const token of cue){
      if(token!=="A"&&token!=="B")throw Error("bad cue")
      for(let t=0;t<hop[+(token==="B")];t++)
        if(packet.step({},{split:cut})[0]!==0)return
    }
    return arrival(packet)
  }
  function arrival(packet){
    const n=cells.length
    const field=packet.save().x
    // Ideal unit coupling gives a single nonzero displacement.
    // Refuse to pick a winner if the signal has spread.
    let hit
    for(let i=0;i<n;i++)if(field[i+1]!==0){
      if(hit || field[i+1]!==1)return
      hit=cells[i]
    }
    return hit
  }
  function ask(cue,{cut=false,swap=false,erode=false,disconnect=false}={}){
    const cell=route(cue,swap?reader.hop.slice().reverse():reader.hop,disconnect)
    if(!cell)return [null,null,null]
    return emit(local(cell,erode),cut)
  }
  function local(cell,erode=false){
    const wave=pulse(cell.tile,reader.probes[cell.phase],true,reader.protect&&!erode)
    // The same three spatial sums and same motor taps for all questions.
    const drive=zeros(3)
    wave.forEach((v,j)=>{drive[2-j%3]+=v})
    return drive
  }
  function emit(drive,cut=false){
    return voice.pulse(taps,cut?zeros(3):drive,taps.map(i=>i+25)).map(y=>Math.abs(y)<1e-9?null:+(y>0))
  }
  // Context in the wave immediately ahead is the outcome of this edit.
  // At the newest boundary the fast receptors carry the present observation.
  const spec=gene.association
  function products(v){
    const out=[1]
    if(spec.basis!=="even")out.push(...v)
    if(spec.basis!=="linear")
      for(let i=0;i<v.length;i++)for(let j=0;j<i;j++)out.push(v[i]*v[j])
    return out
  }
  function features(v){
    const raw=products(v)
    if(!gene.insect?.mirror)return raw
    const twin=products([v[1],v[0],-v[2],v[4],v[3]])
    return raw.map((x,j)=>(x+twin[j])/2)
  }
  if(spec && reader?.keys && (!Array.isArray(reader.keys) ||
     reader.keys.length!==spec.cues.length ||
     reader.keys.some(k=>!row(k,features(zeros(5)).length))))throw Error("bad cue connections")
  function* scan(disconnect=false){
    const packet=launch()
    if(!packet)return
    const latest=pulse(tiles.at(-1),unit,true,true)
    let next=[2,1].map(j=>Math.sign(latest[j]*g.face[j][1]))
    for(let i=0;i<cells.length;i++){
      const cell=arrival(packet)
      if(!cell)return
      const drive=local(cell), previous=drive.map(Math.sign)
      yield {drive,x:features([...previous,...next])}
      next=previous.slice(0,2)
      if(disconnect || packet.step({})[0]!==0)return
    }
  }
  function associate(cue,{cut=false,disconnect=false,oldest=false}={}){
    const k=spec.cues.indexOf(cue)
    if(k<0 || !reader.keys)throw Error("untrained or unknown cue")
    let match
    for(const {drive,x} of scan(disconnect)){
      const score=reader.keys[k].reduce((s,w,j)=>s+w*x[j],0)
      if(score>1e-8){
        match=drive
        if(!oldest)break
      }
    }
    return match?emit(match,cut):[null,null,null]
  }
  // One choice, then a single environmental consequence. The eligibility
  // vector accumulates local stop/pass decisions without retaining events.
  let pending,randomState=saved?.randomState??gene.seed
  if(gene.insect && reader)reader.keys??=spec.cues.map(()=>zeros(features(zeros(5)).length))
  const school=gene.regulation_school
  const directional=school?.context==="trend"
  const slots=school && (school.span+1)*(school.context?3:1)*(directional?3:1)
  const law=school && structuredClone(saved?.law??{
    gain:zeros(slots), samples:zeros(slots),
    recent:spec.cues.map(()=>[]), active:spec.cues.map(()=>false)
  })
  if(school && (!row(law.gain,slots)||!row(law.samples,slots)||
     law.samples.some((n,i)=>!Number.isSafeInteger(n)||n<0||
       !Number.isSafeInteger(law.gain[i])||Math.abs(law.gain[i])>school.horizon*n)||
     !Array.isArray(law.recent)||law.recent.length!==spec.cues.length||
     law.recent.some(a=>!Array.isArray(a)||a.length>school.span||a.some(b=>!Number.isFinite(b)||b<0||b>1))||
     !Array.isArray(law.active)||law.active.length!==spec.cues.length||
     law.active.some(b=>typeof b!=="boolean")))throw Error("bad local regulation memory")
  const familiar=gene.familiarity
  const groups=familiar?.graded?3:2
  const checks=familiar && structuredClone(saved?.checks??{
    probes:spec.cues.map(()=>[]),gain:zeros(groups),samples:zeros(groups),
    ...(familiar.graded?{peak:zeros(spec.cues.length),depth:zeros(spec.cues.length)}:{})})
  if(familiar && (!row(checks.gain,groups)||!row(checks.samples,groups)||
     (familiar.graded&&(!row(checks.peak,spec.cues.length)||checks.peak.some(p=>p<0||p>1)||
       !row(checks.depth,spec.cues.length)||checks.depth.some(d=>!Number.isSafeInteger(d)||d<0)))||
     checks.samples.some((n,i)=>!Number.isSafeInteger(n)||n<0||
       !Number.isSafeInteger(checks.gain[i])||Math.abs(checks.gain[i])>school.horizon*n)||
     !Array.isArray(checks.probes)||checks.probes.length!==spec.cues.length||
     checks.probes.some(a=>!Array.isArray(a)||a.length>familiar.capacity||
       (!a.length&&familiar.mode!=="collect")||
       a.some(p=>!row(p.x,features(zeros(5)).length)||typeof p.stop!=="boolean"))))
    throw Error("invalid familiarity probes")
  function disagreement(k,w){
    return checks.probes[k].reduce((n,p)=>{
      const stop=w.reduce((s,v,j)=>s+v*p.x[j],0)>0
      return n+Number(stop!==p.stop)
    },0)
  }
  function risk(k,w){
    const probes=checks.probes[k]
    if(!probes.length)return 0
    return probes.reduce((sum,p)=>{
      const z=w.reduce((s,v,j)=>s+v*p.x[j],0)
      return sum+1/(1+Math.exp(p.stop?z:-z))
    },0)/probes.length
  }
  // A local feature is a reason to run an experiment, never a stored reply.
  const inquiry=gene.inquiry
  const confirmation=inquiry?.mode==="confirm"
  const search=confirmation||["search","scout","renew"].includes(inquiry?.mode)
  const guarded=search||["guard","probe"].includes(inquiry?.mode)
  const trials=inquiry && structuredClone(saved?.trials??spec.cues.map(()=>[]))
  if(inquiry&&(!Array.isArray(trials)||trials.length!==spec.cues.length||
    trials.some(a=>!Array.isArray(a)||a.length>inquiry.capacity||a.some(t=>
      !row(t.x,features(zeros(5)).length)||typeof t.stop!=="boolean"||
      (guarded&&typeof t.pause!=="boolean")||
      (search&&(![1,2,3].includes(t.target)||!Array.isArray(t.paths)||
        t.paths.length>t.tries||t.paths.some(a=>!Array.isArray(a)||a.length!==t.target||
          a.some(x=>!row(x,t.x.length)))))||
      ![t.misses,t.tries,t.wins,t.successes].every(n=>Number.isSafeInteger(n)&&n>=0)||
      t.misses>inquiry.span||t.tries>=inquiry.span||t.wins>t.tries||
      (t.tries>0&&t.misses!==inquiry.span)))))
    throw Error("invalid local inquiry")
  function candidates(stop){
    return search?{target:stop?2:1,paths:[]}:{}
  }
  function investigate(x,z,p,ordinary){
    const bank=trials[pending.k], stop=z>0
    const confidence=Math.max(p,1-p)
    let t=bank.find(v=>v.x.every((w,j)=>w===x[j]))
    if(t&&t.stop!==stop)Object.assign(t,{stop,misses:0,tries:0,wins:0,successes:0,...candidates(stop),...(guarded?{pause:false}:{})})
    if(confidence<inquiry.confidence){
      if(t)Object.assign(t,{misses:0,tries:0,wins:0,...candidates(stop)})
      return ordinary
    }
    if(!t&&bank.length<inquiry.capacity){
      t={x,stop,misses:0,tries:0,wins:0,successes:0}
      if(guarded)t.pause=false
      Object.assign(t,candidates(stop))
      bank.push(t)
    }
    if(!t)return ordinary
    const testing=t.misses===inquiry.span
    if(testing||stop===ordinary)
      pending.inquiry={t,testing,confidence,index:bank.indexOf(t)}
    if(search&&testing){
      pending.path=[x]
      return t.target===1
    }
    return testing?!stop:ordinary
  }
  function reconsider(bit,w){
    if(!pending.inquiry)return null
    const {t,testing,confidence,index}=pending.inquiry
    const info={index,confidence,stop:t.stop,testing,successes:t.successes}
    if(!testing){
      if(guarded&&bit)t.pause=false
      t.misses=bit||t.pause?0:t.misses+1
      t.successes+=bit
      return {...info,misses:t.misses}
    }
    if(search){
      info.target=t.target
      if(bit&&pending.path.length===t.target)t.paths.push(pending.path)
    }
    t.tries++
    t.wins+=bit
    Object.assign(info,{tries:t.tries,wins:t.wins})
    if(t.tries===inquiry.span){
      if(search){
        const supported=t.paths.find(path=>2*t.paths.filter(other=>
          other.every((x,j)=>x.every((v,i)=>v===path[j][i]))).length>inquiry.span)
        info.supported=Boolean(supported)
        info.write=info.supported&&inquiry.mode!=="scout"
        // Project each tested stop/pass back onto the ordinary shared reader.
        // No path or candidate index is used by the frozen readout.
        if(info.write){
          if(inquiry.mode==="renew")law.recent[pending.k]=[]
          const margin=Math.log(inquiry.confidence/(1-inquiry.confidence))
          for(let pass=0;pass<8;pass++)supported.forEach((x,j)=>{
            const sign=j===supported.length-1?1:-1
            const gap=margin-sign*x.reduce((s,v,i)=>s+v*w[i],0)
            const norm=x.reduce((s,v)=>s+v*v,0)
            if(gap>0)for(let i=0;i<w.length;i++)w[i]+=sign*gap*x[i]/norm
          })
        }
        t.paths=[]
        t.tries=t.wins=0
        if(!supported&&t.target<3&&pending.path.length===t.target){
          t.target++
        }else{
          t.pause=!supported
          t.misses=0
          Object.assign(t,candidates(t.stop))
        }
        return info
      }
      info.supported=2*t.wins>inquiry.span
      info.write=info.supported&&["learn","guard"].includes(inquiry.mode)
      if(guarded)t.pause=t.wins===0
      if(info.write){
        // Reflect the disputed projection, preserving orthogonal components.
        const margin=t.x.reduce((s,v,j)=>s+v*w[j],0)
        const norm=t.x.reduce((s,v)=>s+v*v,0)
        if((margin>0)===t.stop)
          for(let j=0;j<w.length;j++)w[j]-=2*margin*t.x[j]/norm
      }
      Object.assign(t,{misses:0,tries:0,wins:0})
    }
    return info
  }
  const regulation=gene.recovery
  const gauge=regulation && structuredClone(saved?.gauge??{peak:0,mean:0,count:0,confidence:0})
  if(regulation && (!Number.isSafeInteger(gauge.count)||gauge.count<0||
     !Number.isFinite(gauge.confidence)||gauge.confidence<0||gauge.confidence>1||
     !Number.isFinite(gauge.peak)||!Number.isFinite(gauge.mean)||gauge.mean<0||
     gauge.mean>gauge.peak||gauge.peak>1/(1-regulation.retention)))
    throw Error("invalid calibration")
  if(regulation && !["calibrate","pilot"].includes(regulation.mode) && !gauge.count)
    throw Error("missing calibration")
  const regulators=regulation && (structuredClone(saved?.regulators) ??
    spec.cues.map(()=>({pressure:0,active:false})))
  if(regulation && (!Array.isArray(regulators)||regulators.length!==spec.cues.length||
    regulators.some(r=>!Number.isFinite(r.pressure)||r.pressure<0||typeof r.active!=="boolean")))
    throw Error("invalid recovery state")
  function attempt(cue){
    const k=spec.cues.indexOf(cue)
    if(!gene.insect || pending || k<0)throw Error("bad practice request")
    const w=reader.keys[k], trace=zeros(w.length)
    pending={k,trace,confidence:1,depth:0}
    for(const {drive,x} of scan()){
      const z=w.reduce((s,v,j)=>s+v*x[j],0)
      const p=1/(1+Math.exp(-z))
      randomState=(Math.imul(1664525,randomState)+1013904223)>>>0
      const ordinary=randomState/4294967296<p
      let accept=inquiry&&!pending.depth?investigate(x,z,p,ordinary):ordinary
      if(search&&pending.depth&&pending.path){
        pending.path.push(x)
        accept=pending.path.length===pending.inquiry.t.target
      }
      if(familiar?.mode==="collect"&&!pending.probe)
        pending.probe={x,stop:z>0}
      pending.depth++
      pending.confidence*=accept?p:1-p
      for(let j=0;j<w.length;j++)trace[j]+=(Number(accept)-p)*x[j]
      if(accept)return emit(drive)
    }
    return [null,null,null]
  }
  function outcome(bit,probe,confirm){
    if(confirmation ? ![0,1,null].includes(confirm) : confirm!==undefined)
      throw Error("wrong confirmation channel")
    if(!pending || (bit!==0 && bit!==1))throw Error("expected one consequence bit")
    const {k,trace}=pending
    const w=reader.keys[k]
    const lost=familiar?disagreement(k,w):0
    const uncertainty=familiar?.graded?risk(k,w):0
    if(familiar?.graded&&familiar.mode==="collect"){
      checks.peak[k]=Math.max(checks.peak[k],uncertainty)
      if(bit)checks.depth[k]=Math.max(checks.depth[k],pending.depth)
    }
    if(familiar?.mode==="collect"&&bit&&pending.probe){
      const a=checks.probes[k]
      if(a.length<familiar.capacity &&
         !a.some(p=>p.x.every((v,i)=>pending.probe.x[i]===v)))a.push(pending.probe)
    }
    // A forced choice tests a hypothesis, not the ordinary read policy.
    if(guarded&&pending.inquiry?.testing){
      // Only a tested path needs corroboration. A disconnected contact
      // (null) cannot contribute a successful trial. Ordinary reward,
      // selection, confidence and the trigger remain on the old channel.
      const verdict=reconsider(confirmation ? bit*Number(confirm===1) : bit,w)
      const active=law.active[k]
      const info={k,before:active,active,bit,verdict,confidence:pending.confidence}
      pending=undefined
      return info
    }
    for(let i=0;i<w.length;i++)w[i]+=gene.insect.plasticity*(2*bit-1)*trace[i]
    const verdict=inquiry?reconsider(bit,w):null
    let limit=gene.insect.budget, measure
    if(school){
      if(school.school!== (typeof probe==="boolean") || (!school.school && probe!==undefined))
        throw Error("experiment intervention outside school")
      const recent=law.recent[k], before=law.active[k]
      recent.push((directional||school.context==="confidence")?(1-bit)*pending.confidence:bit)
      if(recent.length>school.span)recent.shift()
      const band=school.context?Math.min(2,Math.floor(Math.log2(Math.max(1,Math.hypot(...w))))):0
      const group=recent.length===school.span?
        band*(school.span+1)+Math.round(recent.reduce((a,b)=>a+b,0)):null
      // Change in experienced error burden, keeping the total and row band.
      const delta=directional && group!==null?
        (recent[2]+recent[3])-(recent[0]+recent[1]):0
      const bin=directional && group!==null?3*group+1+Math.sign(delta):group
      const proposed=bin!==null && law.gain[bin]>(school.cost??0)*law.samples[bin]
      const condition=familiar?.graded?
        (lost?2:Number(uncertainty>checks.peak[k])):Number(lost>0)
      const active=school.school?probe:proposed &&
        (!familiar||familiar.mode==="cut"||
          (familiar.mode==="use"&&checks.gain[condition]>0))
      law.active[k]=active
      if(active)limit=school.limit
      measure={k,before,active,bin,size:Math.hypot(...w)}
      if(directional)Object.assign(measure,{delta,group,bit,confidence:pending.confidence})
      if(familiar)Object.assign(measure,{lost,proposed,condition})
      if(inquiry)measure.verdict=verdict
      if(familiar?.graded)Object.assign(measure,{uncertainty,depth:pending.depth,
        longSearch:pending.depth>checks.depth[k]})
    }
    if(regulation){
      const {retention,margin,mode}=regulation
      const high=mode==="pilot"?regulation.high:gauge.peak+1
      const low=mode==="pilot"?regulation.low:gauge.mean
      const cell=regulators[k], before=cell.active
      // A local leaky estimate of how much the sampled path probability
      // exceeds the experienced success rate. Only the queried row learns.
      const error=pending.confidence-bit
      const evidence=mode==="calibrate" || mode==="pilot" || pending.confidence>=gauge.confidence
        ? error : Math.min(0,error)
      cell.pressure=Math.max(0,retention*cell.pressure+evidence-margin)
      if(mode==="calibrate"){
        gauge.peak=Math.max(gauge.peak,cell.pressure)
        gauge.mean+=(cell.pressure-gauge.mean)/++gauge.count
        gauge.confidence+=(pending.confidence-gauge.confidence)/gauge.count
      }else if(mode==="yoked"){
        if(typeof probe!=="boolean")throw Error("missing intervention")
        cell.active=probe
      }else if(mode!=="severed"){
        if(cell.pressure>=high)cell.active=true
        else if(cell.pressure<=low && mode!=="latched")cell.active=false
      }
      if(cell.active)limit=regulation.limit
      measure={k,before,...cell,confidence:pending.confidence,size:Math.hypot(...w)}
    }
    if(limit){
      const size=Math.hypot(...w)
      if(size>limit)
        for(let i=0;i<w.length;i++)w[i]*=limit/size
    }
    pending=undefined
    if(measure)return {...measure,after:Math.hypot(...w)}
  }
  function ground(lessons){
    if(gene.insect)throw Error("no labeled practice on this port")
    const n=features(zeros(5)).length
    const G=range(n).map((_,i)=>range(n).map(j=>i===j?gene.ridge*lessons.length:0))
    const B=spec.cues.map(()=>zeros(n))
    for(const {stream,feedback} of lessons){
      if(stream.length!==2 || !row(feedback,B.length) ||
         feedback.some(y=>y!==0&&y!==1))throw Error("bad single-event practice")
      reset()
      stream.forEach(observe)
      const {x}=scan().next().value
      for(let i=0;i<n;i++){
        for(let j=0;j<n;j++)G[i][j]+=x[i]*x[j]
        for(let k=0;k<B.length;k++)B[k][i]+=x[i]*(2*feedback[k]-1)
      }
    }
    reader.keys=B.map(b=>settle(G,b,[],0,"dense").links.map(e=>e.weight))
    reset()
  }
  function save(){
    if(pending)throw Error("finish the choice before saving")
    const state={gene,reader:structuredClone(reader),tiles:structuredClone(tiles)}
    if(school)state.law=structuredClone(law)
    if(familiar)state.checks=structuredClone(checks)
    if(inquiry)state.trials=structuredClone(trials)
    if(gene.insect)state.randomState=randomState
    if(regulation)Object.assign(state,structuredClone({regulators,gauge}))
    return state
  }
  function teach(lessons,protect){
    // Compare local transport laws by their fit to supervised queries.
    // All candidates see identical presentations. Missing pulses pay full cost.
    const candidates=strides.flatMap(a=>strides.map(b=>({hop:[a,b],rows:[]})))
    for(const {stream,questions} of lessons){
      reset()
      stream.forEach(observe)
      const features=new Map()
      for(const {cue,label} of questions){
        if(!row(label,3)||label.some(y=>y!==0&&y!==1))throw Error("bad feedback")
        for(const c of candidates){
          const hit=route(cue,c.hop)
          if(hit&&!features.has(hit.tile))
            features.set(hit.tile,pulse(hit.tile,unit,true,true))
          c.rows.push({phase:hit?.phase,x:features.get(hit?.tile),label})
        }
      }
    }
    for(const c of candidates){
      c.loss=3*c.rows.filter(r=>!r.x).length
      c.probes=range(width).map(phase=>{
        const strengths=zeros(27)
        const rows=c.rows.filter(r=>r.phase===phase)
        for(let bit=0;bit<3;bit++){
          const ids=range(9).map(i=>3*i+bit)
          const G=range(9).map((_,i)=>range(9).map(j=>i===j?gene.ridge*Math.max(1,rows.length):0))
          const b=zeros(9)
          for(const {x,label} of rows){
            for(let i=0;i<9;i++){
              b[i]+=x[ids[i]]*(2*label[2-bit]-1)
              for(let j=0;j<9;j++)G[i][j]+=x[ids[i]]*x[ids[j]]
            }
          }
          for(const {source,weight} of settle(G,b,[],0,"dense").links)
            strengths[ids[source]]=weight
          for(const {x,label} of rows){
            const y=ids.reduce((sum,i)=>sum+x[i]*strengths[i],0)
            c.loss+=(y-(2*label[2-bit]-1))**2
          }
        }
        return strengths
      })
    }
    const best=candidates.reduce((a,b)=>a.loss<=b.loss?a:b)
    reader={hop:best.hop,probes:best.probes,protect}
    reset()
    return candidates.map(({hop,loss})=>({hop,loss}))
  }
  // Both rehearsal copies send consequences only. Each slot estimates
  // the extra future successes from one intervention in the same context.
  function consolidate(bin,returns){
    if(!school?.school||!Number.isInteger(bin)||bin<0||bin>=slots||
       !Array.isArray(returns)||returns.length!==2||
       returns.some(a=>!row(a,school.horizon)||a.some(b=>b!==0&&b!==1)))
      throw Error("invalid paired rehearsal")
    if(familiar){
      if(familiar.mode!=="pair"||bin>=groups)throw Error("bad rehearsal group")
      checks.samples[bin]++
      checks.gain[bin]+=returns[1].reduce((s,b,i)=>s+b-returns[0][i],0)
      return
    }
    law.samples[bin]++
    law.gain[bin]+=returns[1].reduce((s,b,i)=>s+b-returns[0][i],0)
  }
  function inspectCue(cue){
    const k=spec.cues.indexOf(cue)
    if(!familiar||k<0)throw Error("no familiar cue")
    const w=reader.keys[k]
    if(!familiar.graded)return disagreement(k,w)
    return {lost:disagreement(k,w),risk:risk(k,w),peak:checks.peak[k],
      depth:pending?.depth,usual:checks.depth[k]}
  }
  return {inspectCue,consolidate,observe,ask,save,reset,teach,ground,associate,attempt,outcome}
}
