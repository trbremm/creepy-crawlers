import {read} from './learner.js'

// Four input rows, leftmost is 00. Deterministic shuffle of a single spark sweep.
const xs=[0,1,2,3], env=x=>({a:x>>1,b:x&1})
export function spark(seed,n=4) {
  const trees={}, triples=[]
  let work=0
  function offer(t) {
    const key=xs.map(x=>read(t,env(x))).join('')
    trees[key]??=t
    work+=4*(Array.isArray(t)?4:1)+1
  }
  const leaves=['a','b',0,1].slice(0,n)
  leaves.forEach(offer)
  for(const a of leaves) for(const b of leaves) for(const c of leaves)
    triples.push(['pick',a,b,c])
  while(triples.length && Object.keys(trees).length<8){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    offer(triples.splice(Math.floor(seed/2**32*triples.length),1)[0])
  }
  return {trees,work}
}

// Reference and reconstructed authorization port. Training happens outside a life.
export const teacher=(a,b)=>Number(a && b)
export const gate=Object.freeze({tree:Object.freeze(['pick','a','b',0])})
export function create(cfg,inherited=null){
  const {trees,work}=spark(cfg.seed,cfg.primitives)
  const live=inherited ? [...inherited] : Object.keys(trees)
  // Rebuild missing foreign names from their four bits as lookup entries.
  const fee=work+live.length*cfg.wire
  return {cfg:{...cfg},trees,live,saved:[...live],tick:0,pending:false,
    energy:cfg.energy-fee,exception:false,table:false,suspended:false,
    visits:0,waiting:[],costs:{build:work,copy:fee-work},income:0,
    history:[{kind:'Spark',x:null,guess:null,answer:null,source:'picker',
      delta:-fee,note:live.length+' candidate rules. Construction '+work+', copying '+(fee-work)+'.'}]}
}

export function vote(s,x,bill){
  let ones=0
  for(const h of s.live){
    const t=s.trees[h]
    bill('read',1)
    if(!s.table && Array.isArray(t)) bill('execute',1)
    ones+=s.table || t===undefined ? +h[x] : read(t,env(x))
    bill('tally',1)
  }
  return ones
}

// Cambrian Scientist's minimax split. A tie goes to the first place.
export function choose(s,bill){
  let best=0,q=null
  for(const x of xs){
    const ones=vote(s,x,bill)
    const split=Math.min(ones,s.live.length-ones)
    bill('compare',1)
    if(split>best){best=split;q=x}
  }
  return q
}
export function observe(s,x,y,bill){
  s.live=s.live.filter(h=>{
    bill('filter',2)
    return +h[x]===y
  })
  s.saved=[...s.live]
}

export function step(s){
  const c=s.cfg, before=s.energy
  function bill(k,v){
    s.costs[k]=(s.costs[k]||0)+v
    s.energy-=v
  }
  function record(kind,x,guess,answer,source,note){
    s.history.push({kind,x,guess,answer,source,delta:s.energy-before,note})
    s.tick++
  }
  function sense(x){
    const r=(Math.imul(c.seed+31*s.visits,2654435761)>>>0)
    const y=r%100<c.regular ? ((c.seed*7+8)>>>x)&1 : r>>>31
    return y^Number(s.exception && x===3)
  }
  bill('rent',s.live.length*c.rent)
  if(s.pending && !s.waiting.length && !s.suspended && s.live.length>1){
    const cap=c.ask+c.wire+4*(3*s.live.length+1)+2*s.live.length+1
    bill('gate',1)
    if(read(gate.tree,{a:+s.pending,b:+(s.energy>=cap)})){
      const q=choose(s,bill)
      s.pending=false
      if(q!==null){
        bill('ask',c.ask)
        bill('wire',c.wire)
        const y=sense(q)
        observe(s,q,y,bill)
        return record('Ask',q,null,y,'split','Bought a split. '+s.live.length+' remain.')
      }
    }
  }
  const x=Math.floor(s.visits/c.burst)%4
  const ones=vote(s,x,bill), n=s.live.length
  const guess=+(ones>n/2), y=sense(x)
  const source=n===1?s.live[0]:n?ones+' of '+n:'dark reflex'
  s.visits++
  s.waiting.push([x,guess,y])
  if(s.waiting.length<c.burst)
    return record('Wait',x,guess,null,source,'Prediction sealed until the batch returns.')
  let errors=0
  for(const [k,g,a] of s.waiting){
    errors+=+(g!==a)
    bill('wire',c.wire)
    observe(s,k,a,bill)
    s.income+=55
    s.energy+=55
  }
  bill('miss',errors*c.miss)
  s.waiting=[]
  s.pending=s.live.length>1 && (errors>0 || s.pending)
  record(errors?'Surprise':'Return',x,guess,y,source,
    '+55 per visit. '+errors+' mistakes. '+(!s.live.length?'No rule fits.':s.pending?'A question is waiting.':s.live.length+' remain.'))
}
