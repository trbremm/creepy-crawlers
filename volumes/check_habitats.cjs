const fs=require('node:fs'), assert=require('node:assert/strict')
const H=require('../docs/volume/habitats.js'), rows=require('./results/habitats90.json')
const display={},audit=[]
for(const d of rows.filter(r=>!r.g.uniform)){
  const {kind,seed,g}=d, polyp=kind==='polyp'
  if(seed===29)display[kind]=g
  const trials=[]
  for(const mode of ['live','I','indirect','shared','cut','sham','swap']){
    if(polyp && mode==='swap')continue
    let pass=0,index=0
    for(const angle of polyp?[.4,.6,1.4,1.6,2.4,2.6]:[-143,-81,-36,36,81,143]){
      for(const roll of polyp?[0]:[.46,1.31,2.38]){
        const b=H.create(g,kind,mode,roll)
        assert.equal(b.net.cells.map(c=>c.role).join(''),mode==='shared'?'U'.repeat(12):d.roles)
        const ray=[Math.cos(angle*Math.PI/180),Math.sin(angle*Math.PI/180),0]
        const trace=[]
        for(let i=0;i<(polyp?42:72);i++){
          b.step(mode==='sham'?null:polyp?(i>=2&&i<10?angle:null):ray,polyp?.87:.85)
          assert(Math.abs(Math.hypot(...b.h)-1)<1e-8)
          trace.push({in:b.input,out:b.drive,state:polyp?b.length:b.h})
        }
        const ok=polyp?trace.some(t=>t.state.every(x=>x<=.75))&&b.length.every(x=>x>=.9):
          Math.hypot(...b.h.map((x,j)=>x-ray[j]))<=2*Math.sin(Math.PI/18)
        if(d.raw[mode])assert.equal(ok,d.raw[mode][index].pass)
        pass+=+ok
        if(seed===29 && index===(polyp?2:12))trials.push({mode,angle,roll,trace})
        index++
      }
    }
    console.log(kind,seed,mode,pass,index)
  }
  if(trials.length)audit.push({kind,trials})
}
fs.writeFileSync('volumes/results/habitats90_trace.json',JSON.stringify(audit))
fs.writeFileSync('docs/volume/habitat_genes.js','const habitatGenes='+JSON.stringify(display,null,2)+'\n')
