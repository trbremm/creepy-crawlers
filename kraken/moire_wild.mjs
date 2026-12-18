import {sea,reset,records,dir,boards,read,field,tau,angles,run} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
const rows=[]
for(const [gain,scale] of [[.5,4],[.18,7],[1,1],[.5,12],[.08,4],[.3,1]]){
  reset(0,[])
  const frames=[]
  const score=run(0,records[0],{},frames,380,gain,scale)
  console.log(gain,scale,score,new Set(frames.map(f=>f.mask.join(''))).size)
  rows.push({gain,scale,score,frames})
  writeFileSync(dir+'/wild.json',JSON.stringify(rows))
}
sea.close()
