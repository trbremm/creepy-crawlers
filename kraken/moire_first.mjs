import {hatch} from '../volumes/kraken_fringe_first.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {Socket} from 'node:net'
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')}
const dir=process.argv[2]
const boards=JSON.parse(readFileSync(dir+'/boards.json'))
const tau=Math.PI*2
export function field(p,common){
  return [Math.cos(common+p),Math.sin(common+p),Math.cos(common),Math.sin(common)]
}
function run(board,order,mode='normal',rounds=8192){
  let seed=board.gene.seed+12341
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const pupil=hatch(board)
  const trials=[]
  function episode(organ,p,common,learn,cut={}){
    const target=rand()<.5?-1:1
    const noise=Array.from({length:4},()=>rand()<.5?-1:1)
    const wind=Math.floor((((order*p/tau+.125)%1)+1)%1*4)
    const mask=organ.listen(field(p+(cut.rotate?1.13:0),common),learn,cut)
    let sound=0,n=0
    mask.forEach((v,i)=>{sound+=v*(i===wind?target:noise[i]);n+=v})
    const {side}=organ.hear(sound,learn)
    const score=Number(side===target)-.075*n
    organ.finish(score,learn,{noReturn:mode==='deaf'})
    return [side===target?1:0,n,score,mask[wind],mask.reduce((s,v,i)=>s+v*2**i,0),wind]
  }
  for(let i=0;i<rounds;i++){
    const p=tau*Math.floor(rand()*64)/64
    const row=episode(pupil,p,rand()*tau,true)
    if(i%512===0)trials.push([i,0,0])
    trials.at(-1)[1]+=row[0]
    trials.at(-1)[2]+=row[1]
  }
  const saved=pupil.save()
  function test(cut={}){
    seed=47317
    const organ=hatch(board,saved)
    const rows=Array.from({length:512},(_,j)=>episode(organ,tau*((j%64)+.5)/64,rand()*tau,false,cut))
    const stats=[0,1,2,3].map(k=>rows.reduce((s,r)=>s+r[k],0))
    return {stats,masks:rows.slice(0,64).map(r=>r[4])}
  }
  const intact=test()
  assert.deepEqual(intact,test())
  const result={order,mode,saved,trials,intact,cut:test({bud:true}),rotate:test({rotate:true})}
  console.log(board.gene.seed,order,mode,saved.cells.map(c=>c.order),intact.stats,result.cut.stats)
  return result
}
const records=[]
for(const board of boards)for(const h of [2,3]){
  records.push(run(board,h))
  writeFileSync(dir+'/first.json',JSON.stringify(records)+'\n')
}
