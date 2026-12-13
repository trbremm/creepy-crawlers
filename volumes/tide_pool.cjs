const T=require('../docs/volume/tide.js'), fs=require('node:fs'), assert=require('node:assert')
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length
const mean=rows=>Object.fromEntries(Object.keys(rows[0]).map(k=>[k,avg(rows.map(r=>r[k]))]))
const flows=[1,2.4], fresh=[871144,243271,669294,983316]
function live(g,seed,flow,mode,drive){
  const b=T.birth(g,seed,mode), sums=new Float64Array(T.N)
  while(b.health>0){
    T.step(b,flow,-1,drive)
    for(let i=0;i<T.N;i++) sums[i]+=b.muscle[i]
    assert(b.t<=267 && Number.isFinite(b.health))
  }
  return {b,tonic:sums.map(v=>v/b.t)}
}
function describe(b){
  let reciprocal=0, links=0, silent=0, motor=0, span=0
  b.cells.forEach((c,i)=>{
    motor+=+c.motor
    for(const e of c.links){
      links++; span+=e.d; silent+=+(e.score===0)
      reciprocal+=+b.cells[e.j].links.some(f=>f.j===i)
    }
  })
  return {ticks:b.t,alive150:+(b.t>150),effort:b.effort/b.t,damage:b.damage/b.t,
    energy:b.energy/b.t,touch:b.contacts/b.t,reciprocal:reciprocal/links,
    span:span/links,zero:silent/links,motor,gain:b.g.gain,threshold:b.g.threshold,
    lag:b.g.lag,relay:b.g.relay}
}
function test(pop,mode,flow,details=false){
  const result={}
  for(const g of pop) for(const seed of fresh){
    const {b,tonic}=live(g,seed,flow,mode)
    ;(result.main??=[]).push(describe(b))
    if(details) for(const m of ['passive','cut','shuffle','tonic','quiet','intact']){
      const twin=m==='quiet'?{...g,gain:0}:g
      const x=live(twin,seed,flow,m,m==='tonic'?tonic:null).b
      ;(result[m]??=[]).push(describe(x))
    }
  }
  return Object.fromEntries(Object.entries(result).map(([m,rows])=>[m,mean(rows)]))
}
function evolve(seed,arm,start){
  let pop=start
  const mode=arm==='drift'?'learn':arm, history=[]
  for(let gen=0;gen<16;gen++){
    const water=seed*10000+gen*177
    const scores=pop.map(g=>avg(flows.map(f=>live(g,water,f,mode).b.t)))
    history.push(scores)
    pop=T.breed(seed,gen,arm,pop,scores)
  }
  return {history,pop}
}
const data=[]
for(const seed of [11,29,47]){
  const r=T.random(seed*72071), start=Array.from({length:20},()=>T.founder(r))
  for(const arm of ['founder','learn','drift','shuffle','intact']){
    const {history,pop}=arm==='founder'?{history:[],pop:start}:evolve(seed,arm,start)
    const tests=flows.map(f=>test(pop,['shuffle','intact'].includes(arm)?arm:'learn',f,arm==='learn'))
    data.push({seed,arm,history,pop,tests})
    console.log(seed,arm,tests.map(x=>Object.values(x).map(y=>y.ticks.toFixed(2)).join(' ')))
  }
}
fs.writeFileSync('volumes/results/tide85.json',JSON.stringify(data))
for(const arm of ['founder','learn','drift','shuffle','intact']){
  for(let f=0;f<2;f++){
    const trials=data.filter(d=>d.arm===arm).map(d=>d.tests[f])
    for(const m of Object.keys(trials[0])){
      const v=mean(trials.map(d=>d[m]))
      console.log(arm,flows[f],m,Object.values(v).map(x=>x.toFixed(5)).join(' '))
    }
  }
}
