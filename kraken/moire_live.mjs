import {sea,reset,records,dir,boards,read,field,tau,angles,run} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
const i=Number(process.argv[3]??0),record=records.filter(r=>r.order===2)[i]
const rows=[]
for(const cut of [{},{bud:true},{quiet:true}]){
  reset(i,[])
  const frames=[]
  if(cut.quiet)sea.brain.cut.quiet=true
  const score=run(i,record,cut,frames,900,.18,7)
  const changes=frames.filter((f,j)=>j&&String(f.mask)!==String(frames[j-1].mask)).length
  rows.push({cut,score,changes})
  console.log(i,cut,score,changes)
  if(!cut.bud&&!cut.quiet)writeFileSync(dir+'/movie'+i+'.json',JSON.stringify({frames,score}))
  writeFileSync(dir+'/live'+i+'.json',JSON.stringify(rows)+'\n')
}
sea.close()
