// node volumes/inherit.cjs train from the root. Selection uses time to exhaustion.
const fs=require('node:fs'),assert=require('node:assert/strict')
const H=require('../docs/volume/habitats.js')
const rows=require('./results/habitats90.json').filter(d=>!d.g.uniform&&d.seed===29)
const base=Object.fromEntries(rows.map(r=>[r.kind,r.g]))
const {cos,sin,PI,min,max}=Math
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length
const rng=seed=>()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
const roles=['R','I','M'],arms=['static','local','pool'],seeds=[11,29,47]
function mutate(r,arm,parent){
  function gene(old,lo,hi){
    let x=!parent||r()<.04?r():max(0,min(1,(old-lo)/(hi-lo)+(r()<.26?.33*(r()+r()-1):0)))
    return lo+x*(hi-lo)
  }
  const learning={mix:gene(parent?.mix,.025,.5)}
  for(const role of roles){
    const p=parent?.[role]||{}
    const v={base:gene(p.base,-2,4),gate:gene(p.gate,-1.5,1.5),rate:gene(p.rate,.02,1),
      half:gene(p.half,0,10),bias:gene(p.bias,-4,4),slope:gene(p.slope,-2,2),
      release:gene(p.release,0,1),receive:gene(p.receive,-12,12)}
    v.retain=.5**(1/2**v.half)
    if(arm==='static')v.gate=2
    if(arm!=='pool')v.receive=v.release=0
    learning[role]=v
  }
  return learning
}
const {course,advance}=require('../docs/volume/seasons.js')
function life(kind,dna,world,options={}){
  const b=H.create({...base[kind],learning:dna},kind,'live',world.roll)
  const p=b.net.plastic
  Object.assign(p,options.plastic)
  if(options.fixed)p.enabled=true
  if(options.memory)for(const c of b.net.cells){
    c.memory=options.memory[c.id]
    c.sensitivity=2**max(-2,min(4,c.gene.base+c.memory))
    assert.equal(c.sensitivity,options.readout[c.id])
  }
  let reserve=12,loss=0,hits=0,effort=0,progress=0
  for(const e of world.events){
    for(let i=0;i<e.duration;i++){
      if(options.record)options.record.push(p.level)
      const step=advance(b,e,i)
      hits+=+step.hit
      effort+=step.work
      progress+=step.advance
      loss=step.loss
      reserve-=loss
      if(reserve<=0&&!options.full)return {ticks:b.t+reserve/loss,hits,effort,progress}
    }
  }
  assert(options.full,'course too short')
  return {reserve,memory:b.net.cells.map(c=>c.memory),readout:b.net.cells.map(c=>c.sensitivity),hits,progress}
}
const file='volumes/results/inherit95.json'
function train(){
  const data=[]
  for(const kind of Object.keys(base))for(const seed of seeds)for(const arm of arms){
    const r=rng(seed*71563)
    let pop=Array.from({length:16},()=>mutate(r,arm)),history=[]
    const founders=pop
    for(let gen=0;gen<16;gen++){
      const worlds=[0,1].map(i=>course(91337*seed+19571*gen+605839*i,kind))
      const rank=pop.map(dna=>({dna,t:mean(worlds.map(w=>life(kind,dna,w).ticks))})).sort((a,b)=>b.t-a.t)
      history.push(rank.map(x=>x.t))
      pop=rank.map(x=>x.dna)
      if(gen<15)pop=pop.map((_,i)=>i<3?pop[i]:mutate(r,arm,pop[Math.floor(r()*5)]))
    }
    data.push({kind,seed,arm,founders,pop,history})
    console.log(kind,seed,arm,mean(history[0]).toFixed(1),mean(history.at(-1)).toFixed(1))
  }
  fs.writeFileSync(file,JSON.stringify(data))
}
if(process.argv[2]==='train')train()
module.exports={base,life,course,roles,arms,seeds,mean,file}
