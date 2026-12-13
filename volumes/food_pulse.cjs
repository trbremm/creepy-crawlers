// One imposed muscle pulse at first touch. Baseline is quiet in both branches.
const T=require('../docs/volume/plankton.js'), old=require('./results/tide85.json')
const g={...old.find(d=>d.arm==='learn').pop[0],gain:0}
for(const flow of [1,2.4])for(let seed=333;seed<341;seed++){
  const b=T.birth(g,seed)
  while(b.first<0 && b.t<24)T.step(b,flow)
  if(b.first<0){console.log(flow,seed,'miss');continue}
  const a=structuredClone(b), patch=b.beads[0].patch
  const c=b.cells.find(v=>v.motor && (v.p===patch||v.q===patch))
  if(!c){console.log(flow,seed,patch,'no motor');continue}
  const drive=new Float64Array(T.N)
  drive[c.p]=(1-c.f)/Math.max(1,b.weight[c.p])
  drive[c.q]=c.f/Math.max(1,b.weight[c.q])
  for(let i=0;i<12;i++){
    T.step(a,flow,-1,i===0?drive:null)
    T.step(b,flow)
  }
  console.log(flow,seed,patch,b.touchTicks,a.touchTicks,(a.health-b.health).toFixed(5))
}
