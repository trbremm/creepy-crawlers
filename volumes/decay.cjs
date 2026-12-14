const fs=require('node:fs'),assert=require('node:assert/strict')
const {base,life,course,roles,mean,file}=require('./inherit.cjs')
const H=require('../docs/volume/habitats.js')
const {fresh,results}=require('./results/inherit95_test.json')
const data=JSON.parse(fs.readFileSync(file))
const pick=(kind,seed)=>data.find(d=>d.arm==='pool'&&d.kind===kind&&d.seed===seed).pop[0]
const chosen={polyp:pick('polyp',11),larva:pick('larva',29)}
const g=chosen.larva
const controls={}
for(const role of ['none',...roles,'all']){
  const dna=structuredClone(g)
  for(const key of roles)if(role===key||role==='all')dna[key].retain=1
  const trials=fresh.map(seed=>life('larva',dna,course(seed,'larva')).ticks)
  controls[role]=trials
  console.log('decay blocked',role,mean(trials))
}
const row=results.find(d=>d.seed===29&&d.arm==='pool'&&d.kind==='larva')
assert.deepEqual(row.trials.map(t=>t.live),controls.none)
assert.deepEqual(row.trials.map(t=>t.keep),controls.all)
const b=H.create({...base.larva,learning:g},'larva','live',.46)
const gap=[]
for(let i=0;i<72;i++)b.step([0,1,0],.03)
for(let i=0;i<=200;i++){
  if([0,20,40,100,200].includes(i)){
    const state=Object.fromEntries(roles.map(role=>{
      const cells=b.net.cells.filter(c=>c.role===role&&c.learn)
      return [role,mean(cells.map(c=>Math.abs(c.memory)))]
    }))
    gap.push({i,...state});console.log(i,state)
  }
  b.step(null)
}
for(const role of roles)if(gap[1][role]>1e-10)
  assert(Math.abs(gap[4][role]/gap[1][role]-g[role].retain**180)<1e-8)
fs.writeFileSync('volumes/results/inherit95_decay.json',JSON.stringify({controls,gap},null,2))
fs.writeFileSync('docs/volume/learning_genes.js','const learningGenes='+JSON.stringify(chosen,null,2)+'\n')
