import {sea,reset,records,boards,field,tau,angles} from './moire_tank.mjs'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {hatch,routeLight} from '../volumes/kraken_fringe.mjs'
const i=Number(process.argv[3])
const record=records.filter(r=>r.order===4&&r.mode==='normal')[i]
const pupil=hatch(boards[i],record.saved)
reset(i,[])
for(let t=0;t<124;t++)sea.step()
const born=sea.save()
const rows=[]
const count=bits=>bits.reduce((a,b)=>a+b,0)
const masks=Array.from({length:16},(_,m)=>[0,1,2,3].map(k=>(m>>k)&1))
for(const shift of [-.4,.4]){
  const cases=[]
  // Invisible pressure source. Keep the earlier nuisance pattern within pairs.
  for(let k=0;k<8;k++)for(const target of [-1,1]){
    const p=tau*((k*5%16)+shift)/16
    const waves=field(p,.79*k)
    const wind=Math.floor((((record.order*p/tau+.125)%1)+1)%1*4)
    const noise=Array.from({length:4},(_,j)=>((k>>(j%3))&1)?1:-1)
    noise[wind]=target
    const mask=pupil.listen(waves)
    pupil.hear(0);pupil.finish(0)
    cases.push({waves,wind,target,mask,noise})
  }
  for(const angle of [-.08,0,.08]){
    let start
    for(const [j,c] of cases.entries()){
      // Branch the actual decision, holding its number of purchases fixed.
      for(const mask of masks.filter(x=>count(x)===count(c.mask))){
        sea.restore(born)
        const raw=sea.sense.bind(sea)
        const chosen=pupil.listen(c.waves)
        assert.deepEqual(chosen,c.mask)
        const arm=mask.every((x,k)=>x===chosen[k])?'live':'alternative'
        const {side,v}=pupil.hear(mask.reduce((a,x,k)=>a+x*c.noise[k],0))
        pupil.finish(0)
        sea.sense=()=>{const s=raw();s.eye=routeLight(s.eye,angles,v);return s}
        sea.foodCount=2
        const [x,z]=sea.center
        for(const k of [0,1]){
          const a=sea.d.qpos[2]+(2*k-1)*1.14+angle
          sea.place(k,[x+1.53*Math.cos(a),z+1.53*Math.sin(a)])
        }
        sea.mj.mj_forward(sea.m,sea.d)
        const state=[...sea.d.qpos,...sea.d.qvel]
        start??=state
        assert.deepEqual(state,start)
        let first=0,held=0,at=-1
        for(let t=0;t<80+(at>=0?24:0);t++){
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
        rows.push({shift,angle,arm,j,wind:c.wind,target:c.target,mask,first,at,held,side,v})
      }
    }
  }
}
assert.deepEqual(pupil.save(),record.saved)
sea.close()
writeFileSync(process.argv[4]+'/value'+i+'.jsonl',rows.map(r=>JSON.stringify(r)).join('\n')+'\n')
