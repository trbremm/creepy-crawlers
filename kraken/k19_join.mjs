// Offline comparison only. Frozen controls never drive an animal.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {hatch} from '../volumes/kraken_fringe.mjs'
const read=name=>JSON.parse(readFileSync(name+'.json'))
const dir='kraken/results/', boards=read(dir+'moire-v1/boards')
const records=read(dir+'moire-v1/learning').filter(r=>r.mode==='normal')
const tau=2*Math.PI
const field=(p,c)=>[Math.cos(c+p),Math.sin(c+p),Math.cos(c),Math.sin(c)]
const sound=(mask,noise)=>mask.reduce((s,x,k)=>s+x*noise[k],0)
const sum=a=>a.reduce((s,x)=>s+x,0)
const bits=m=>[0,1,2,3].map(k=>(m>>k)&1)
const results={earned:[],original:[],offsets:[],receivers:{}}
for(const [i,board] of boards.entries()){
  const {rows,arms}=read(dir+'earned-v1/exam'+i)
  const offsets=readFileSync(dir+'k19/offset'+i+'.jsonl','utf8').trim().split(/\r?\n/).map(x=>JSON.parse(x))
  for(const shift of [0,2]){
    const paid=rows.filter(r=>!r.sham&&r.shift===shift&&r.bits<8&&r.fee===.05)
      .sort((a,b)=>a.bits-b.bits).map(r=>[r.target,...r.paid.slice(0,3)])
    assert.equal(paid.length,8)
    const slice=a=>a.slice(shift*4,shift*4+8)
    const held=a=>a.filter(([t,f,h])=>t===f&&h>=25).length
    results.earned.push({i,shift,paid:held(paid),fixed:held(slice(arms.fixed)),
      dormant:held(slice(arms.dormant)),cut:held(slice(arms.cut)),
      exact:paid.filter((r,j)=>r.every((x,k)=>x===slice(arms.dormant)[j][k])).length})
  }
  for(const order of [2,3,4]){
    const r=records[3*i+order-2]
    assert.equal(r.order,order)
    const live=hatch(board,r.saved)
    const bank=Array.from({length:6},(_,order)=>{
      const copy=structuredClone(r.saved)
      for(const cell of copy.cells)cell.order=order
      return hatch(board,copy)
    })
    function listen(waves){
      const mask=live.listen(waves)
      const all=bank.map(p=>{
        const m=p.listen(waves)
        p.hear(0);p.finish(0)
        return m
      })
      const selected=r.saved.cells.map((c,k)=>all[c.order][k])
      assert.deepEqual(selected,mask)
      return {mask,all}
    }
    function hear(waves,mask,noise){
      live.listen(waves)
      const result=live.hear(sound(mask,noise))
      live.finish(0)
      return result
    }
    let seed=47317
    const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
    const hits=Array(6).fill(0),opens=Array(6).fill(0)
    const changed=Array(6).fill(0),reversed=Array(6).fill(0)
    let correct=0
    for(let j=0;j<512;j++){
      const c=rand()*tau,p=tau*((j%64)+.5)/64
      const target=rand()<.5?-1:1
      const noise=bits(0).map(()=>rand()<.5?-1:1)
      noise[Math.floor(((order*p/tau+.125)%1)*4)]=target
      const waves=field(p,c)
      const {mask,all}=listen(waves)
      assert.deepEqual(mask,bits(r.intact.masks[j%64]))
      const choice=live.hear(sound(mask,noise)).side
      correct+=+(choice===target)
      live.finish(0)
      all.forEach((m,k)=>{
        const side=hear(waves,m,noise).side
        hits[k]+=+(side===target)
        changed[k]+=+m.some((x,j)=>x!==mask[j])
        reversed[k]+=+(side!==choice)
        opens[k]+=sum(m)
      })
    }
    assert.equal(correct,r.intact.stats[0])
    results.original.push({i,order,correct,opened:r.intact.stats[1],hits,opens,changed,reversed})
    if(order===4)for(const shift of [-.4,.4]){
      const fixed=Array(16).fill(0)
      let good=0,bought=0
      const panel=offsets.filter(x=>x.angle===0&&x.shift===shift&&x.arm==='live')
      assert.equal(panel.length,16)
      for(const x of panel){
        const k=x.j>>1,p=tau*((5*k%16)+shift)/16
        const waves=field(p,.79*k)
        const noise=bits(0).map((_,j)=>((k>>(j%3))&1)?1:-1)
        noise[x.wind]=x.target
        const {mask}=listen(waves)
        assert.deepEqual(mask,x.mask)
        const {side,v}=live.hear(sound(mask,noise))
        live.finish(0)
        assert.deepEqual([side,v],[x.side,x.v])
        bought+=sum(mask)
        good+=+(side===x.target)
        for(let m=0;m<16;m++)fixed[m]+=+(hear(waves,bits(m),noise).side===x.target)
      }
      results.offsets.push({i,shift,good,bought,fixed})
    }
    assert.deepEqual(live.save(),r.saved)
  }
}
const {panels}=read('log/2026-12-19/0211-kraken-reserve')
for(const [key,panel] of Object.entries(panels)){
  const lags=panel.report.arms.flatMap(a=>a.lags)
  assert.equal(lags.length,4)
  results.receivers[key]=lags[0].pass_seeds.filter(s=>lags.every(l=>l.pass_seeds.includes(s)))
}
console.log(JSON.stringify(results,null,2))
