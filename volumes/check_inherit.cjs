const fs=require('node:fs'),assert=require('node:assert/strict')
const H=require('../docs/volume/habitats.js')
const {base,life,course,roles,mean,file}=require('./inherit.cjs')
const data=JSON.parse(fs.readFileSync(file))
const fresh=Array.from({length:12},(_,i)=>7358531+i*367771)
const summary=a=>Object.fromEntries(Object.keys(a[0]).map(k=>[k,mean(a.map(x=>x[k]))]))
const round=x=>+x.toFixed(2)
function transfer(kind,g,seed){
  const mem=[false,true].map(weak=>life(kind,g,course(seed+37129,kind,3,weak),{full:true}))
  const costs=[false,true].map(weak=>mem.map(({memory,readout})=>life(kind,g,course(seed,kind,2,weak),
    {full:true,memory,readout,plastic:{lock:true}}).reserve))
  return {match:(costs[0][0]+costs[1][1]-costs[0][1]-costs[1][0])/2,
    separation:mean(mem[0].memory.map((x,i)=>Math.abs(x-mem[1].memory[i])))}
}
function check(d){
  const {kind,seed,arm,pop,founders}=d,g=pop[0]
  const rolesUsed=H.create({...base[kind],learning:g},kind).net.cells.map(c=>c.learn?c.role:'-').join('')
  const trials=fresh.map(s=>{
    const w=course(s,kind),record=[]
    const run=(dna,plastic={},extra={})=>life(kind,dna,w,{plastic,...extra}).ticks
    const live=run(g,{},{record})
    const cut=Math.floor(record.length/2)
    const tape=record.slice(cut).concat(record.slice(0,cut))
    assert.equal(live,run(g,{tape:record}))
    const metrics={live,lock:run(g,{lock:true}),keep:run(g,{noDecay:true}),mute:run(g,{mute:true}),
      shift:run(g,{tape}),old:run(undefined,{}, {fixed:true}),original:run(undefined),
      founders:mean(founders.map(x=>run(x))),last:mean(pop.map(x=>run(x))),
      ...transfer(kind,g,s)}
    for(const role of roles)metrics['no'+role]=run({...g,[role]:{...g[role],gate:2}})
    if(arm==='static')assert(live===metrics.lock&&live===metrics.keep&&live===metrics.mute)
    return metrics
  })
  const results=summary(trials)
  console.log(kind,seed,arm,rolesUsed,...Object.values(results).map(round))
  return {kind,seed,arm,rolesUsed,results,trials}
}
console.log('body seed arm learners live lock keep mute shift old original founders last match separation noR noI noM')
const results=data.map(check)
fs.writeFileSync('volumes/results/inherit95_test.json',JSON.stringify({fresh,results}))
