import {sea,reset,records,dir,boards,read,field,tau,angles} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {hatch,routeLight} from '../volumes/kraken_fringe.mjs'
const i=Number(process.argv[3]),extend=process.argv[4]==='extend'
const record=records.filter(r=>r.order===4&&r.mode==='normal')[i]
const pupil=hatch(boards[i],record.saved)
reset(i,[])
for(let t=0;t<124;t++)sea.step()
const born=sea.save()
const cases=[]
// Invisible pressure source. Other bands have independent balanced directions.
for(let k=0;k<8;k++)for(const target of [-1,1]){
  const p=tau*((k*5%16)+.03125)/16
  const waves=field(p,.79*k)
  const wind=Math.floor((((record.order*p/tau+.125)%1)+1)%1*4)
  const noise=Array.from({length:4},(_,j)=>((k>>(j%3))&1)?1:-1)
  noise[wind]=target
  const mask=pupil.listen(waves)
  pupil.hear(0);pupil.finish(0)
  cases.push({waves,wind,target,mask,noise})
}
const rows=[]
for(const arm of ['live','cut','replay']){
  const starts=[]
  for(const [j,c] of cases.entries()){
    sea.restore(born)
    const raw=sea.sense.bind(sea)
    const m=pupil.listen(c.waves,false,{bud:arm==='cut'})
    const mask=arm==='replay'?cases[(j*5+3)%16].mask:m
    const {side,v}=pupil.hear(mask.reduce((a,x,k)=>a+x*c.noise[k],0))
    pupil.finish(0)
    sea.sense=()=>{const s=raw();s.eye=routeLight(s.eye,angles,v);return s}
    sea.foodCount=2
    const [x,z]=sea.center
    for(const k of [0,1]){
      const a=sea.d.qpos[2]+(2*k-1)*1.14
      sea.place(k,[x+1.53*Math.cos(a),z+1.53*Math.sin(a)])
    }
    sea.mj.mj_forward(sea.m,sea.d)
    starts.push([...sea.d.qpos,...sea.d.qvel])
    let first=0,held=0,at=-1
    for(let t=0;t<80+(extend&&at>=0?24:0);t++){
      sea.step()
      const hits=[false,false]
      for(let n=0;n<sea.d.ncon;n++){
        const pair=sea.d.contact.get(n)
        for(const g of pair.geom)if(g===65||g===66)hits[g-65]=true
        pair.delete?.()
      }
      if(at<0&&hits.some(Boolean)){at=t;first=+hits[1]-hits[0]}
      if(at>=0){
        if(!first||!hits[(first+1)/2]||++held===25)break
      }
    }
    delete sea.sense
    rows.push({arm,j,target:c.target,mask,first,at,held,side,v})
  }
  assert.ok(starts.every(a=>a.every((x,j)=>x===starts[0][j])))
  const r=rows.filter(x=>x.arm===arm)
  console.log(i,arm,r.filter(x=>x.side===x.target).length,r.filter(x=>x.first===x.target&&x.held>=25).length,r.map(x=>x.first))
  writeFileSync(dir+(extend?'/extended':'/reaches')+i+'.json',JSON.stringify({cases,rows})+'\n')
}
sea.close()
