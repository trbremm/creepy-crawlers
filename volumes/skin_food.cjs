const T=require('../docs/volume/plankton.js'), old=require('./results/tide85.json')
const fs=require('node:fs'), assert=require('node:assert/strict')
const flows=[1,2.4], fresh=[719363,408429,115784,939405]
const avg=a=>a.reduce((s,x)=>s+x,0)/a.length
const mean=rows=>Object.fromEntries(Object.keys(rows[0]).map(k=>[k,avg(rows.map(r=>r[k]))]))
function finish(b,f){
  while(b.health>0)T.step(b,f)
  assert(b.t<668 && Number.isFinite(b.health) && b.taken<=18)
  return b.t
}
function test(g,seed,f,mode){
  const b=T.birth(mode==='quiet'?{...g,gain:0}:g,seed,mode,mode!=='off')
  let twin
  while(b.t<24){
    T.step(b,f)
    if(b.first===b.t-1 && mode==='learn'){
      twin=structuredClone(b)
      twin.mode='passive'
    }
    assert(b.health>0)
  }
  const first=b.taken, reserve=b.health
  if(twin)while(twin.t<24)T.step(twin,f)
  const ticks=finish(b,f), edges=b.cells.flatMap(c=>c.links)
  return {ticks,first,reserve,contact:+(b.first>=0&&b.first<24),
    cloneIntake:twin?first-twin.taken:0,cloneNet:twin?reserve-twin.health:0,
    food:b.taken,per100:b.taken*100/ticks,effort:b.effort/ticks,
    inactive:+(b.effort===0),cost:b.energy/ticks,damage:b.damage/ticks,
    zero:edges.filter(e=>!e.score).length/edges.length,
    allZero:+edges.every(e=>!e.score),span:avg(edges.map(e=>e.d)),
    reciprocal:avg(b.cells.map((c,i)=>avg(c.links.map(e=>+b.cells[e.j].links.some(v=>v.j===i))))),
    motors:g.cells.filter(c=>c.motor).length,gain:g.gain,threshold:g.threshold,relay:g.relay,lag:g.lag}
}
function run(seed,arm){
  let pop=old.find(x=>x.seed===seed&&x.arm==='founder').pop
  const history=[]
  if(arm==='prior')pop=old.find(x=>x.seed===seed&&x.arm==='learn').pop
  else if(arm!=='founder')for(let gen=0;gen<16;gen++){
    const scores=pop.map(g=>avg(flows.map(f=>finish(T.birth(g,seed*10000+gen*177,'learn',arm!=='off'),f))))
    history.push(scores)
    pop=T.breed(seed,gen,arm,pop,scores)
  }
  const trials=flows.map(f=>Object.fromEntries((arm==='fed'?['learn','quiet','passive','cut','shuffle','off']:['learn'])
    .map(m=>[m,pop.flatMap(g=>fresh.map(s=>test(g,s,f,m)))])))
  return {seed,arm,history,pop,trials}
}
const data=[]
for(const seed of [11,29,47])for(const arm of ['founder','fed','off','drift','prior']){
  const d=run(seed,arm)
  data.push(d)
  console.log(seed,arm,...d.trials.map(t=>mean(t.learn).ticks.toFixed(3)))
}
fs.writeFileSync('volumes/results/food88.json',JSON.stringify({flows,fresh,data}))
const report=[]
for(const arm of ['founder','fed','off','drift','prior'])for(const [i,flow] of flows.entries()){
  const batch=data.filter(d=>d.arm===arm)
  for(const mode of Object.keys(batch[0].trials[i])){
    const rows=batch.flatMap(d=>d.trials[i][mode])
    report.push({arm,flow,mode,...mean(rows)})
  }
}
fs.writeFileSync('volumes/results/food88.csv',[Object.keys(report[0]),...report.map(r=>Object.values(r))].join('\n')+'\n')
