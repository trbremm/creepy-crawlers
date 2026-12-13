const H=require('../docs/volume/habitats.js'),fs=require('node:fs')
const {PI,sin,cos,min,max,acos}=Math
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length
const rng=seed=>()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
const limits={phase:[-PI,PI],shift:[-PI,PI],wire:[1.15,3.25],affinity:[-PI,PI],
  gain:[.4,4],relay:[.6,8],hold:[0,.55],adapt:[0,.48],threshold:[.005,.3]}
function genome(r,uniform,parent){
  const g={uniform}
  for(const [k,[lo,hi]] of Object.entries(limits)){
    g[k]=!parent||r()<.04?lo+r()*(hi-lo):
      min(hi,max(lo,parent[k]+(r()<.4?.21*(hi-lo)*(r()+r()-1):0)))
  }
  return g
}
function cases(kind,fresh){
  if(kind==='polyp')return [0,1,2].flatMap(i=>(fresh?[.4,.6]:[.5]).map(d=>({cue:i+d,roll:0,amp:fresh?.87:1})))
  return (fresh?[-143,-81,-36,36,81,143]:[-115,-55,55,115]).flatMap(deg=>
    (fresh?[.46,1.31,2.38]:[0]).map(roll=>({cue:[cos(deg*PI/180),sin(deg*PI/180),0],roll,amp:fresh?.85:1})))
}
function trial(g,kind,{cue,roll,amp},mode='live',rnd){
  const b=H.create(g,kind,mode,roll,rnd)
  if(kind==='polyp'){
    let peak=0,remote=0
    for(let i=0;i<42;i++){
      b.step(i>=2&&i<10&&mode!=='sham'?cue:null,amp)
      peak=max(peak,1-max(...b.length))
      remote=max(remote,b.drive[cue<1.5?2:0])
    }
    const residual=1-min(...b.length)
    return {peak,remote,residual,pass:peak>=.25&&residual<=.10,score:peak-1.6*residual}
  }
  let alignment=0
  for(let i=0;i<72;i++){
    b.step(mode==='sham'?null:cue,amp)
    alignment+=H.dot(b.h,cue)
  }
  const dot=min(1,max(-1,H.dot(b.h,cue)))
  return {angle:acos(dot)*180/PI,pass:dot>=cos(PI/9),score:dot+alignment/72}
}
function select(seed,kind,uniform){
  const r=rng(seed*311),train=cases(kind,false)
  let pop=Array.from({length:28},()=>genome(r,uniform))
  for(let i=0;i<16;i++){
    const rank=pop.map(g=>({g,v:mean(train.map(c=>trial(g,kind,c).score))})).sort((a,b)=>b.v-a.v)
    if(i===15)return rank[0].g
    pop=rank.slice(0,4).map(x=>x.g)
    while(pop.length<28)pop.push(genome(r,uniform,rank[Math.floor(r()*6)].g))
  }
}
function test(seed,kind,uniform){
  const g=select(seed,kind,uniform),set=cases(kind,true),rng2=rng(seed)
  const cells=H.create(g,kind).net.cells
  const roles=cells.map(c=>c.role).join('')
  const modes=['live','blind','motor','cut','sham',...(kind==='larva'?['swap']:[]),
    ...uniform?[]:['I','randomI','randomR','randomM','permute']]
  const summary={},raw={}
  for(const m of modes){
    const reps=m.startsWith('random')||m==='permute'?12:1
    const a=Array.from({length:reps},()=>set.map(c=>trial(g,kind,c,m,rng2))).flat()
    raw[m]=a
    summary[m]={pass:a.filter(t=>t.pass).length,n:a.length,mean:mean(a.map(t=>t.peak??t.angle)),
      remote:kind==='polyp'?mean(a.map(t=>t.remote)):null}
  }
  console.log(seed,kind,roles,Object.entries(summary).map(([m,v])=>m+'='+v.pass+'/'+v.n+'@'+v.mean.toFixed(3)).join(' '))
  return {seed,kind,g,roles,summary,raw}
}
const results=[]
for(const kind of ['polyp','larva'])for(const uniform of [false,true])for(const seed of [11,29,47])
  results.push(test(seed,kind,uniform))
fs.writeFileSync('volumes/results/habitats90.json',JSON.stringify(results))
