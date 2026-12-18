import {hatch} from '../volumes/kraken_fringe.mjs'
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
function run(board,order,mode='normal',rounds=12288,prior=null,tape=[]){
  let seed=board.gene.seed+12341
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const pupil=hatch(board,prior??undefined)
  if(prior)seed+=21775
  let step=0
  const trials=[]
  function episode(organ,p,common,learn,cut={}){
    const target=rand()<.5?-1:1
    const noise=Array.from({length:4},()=>rand()<.5?-1:1)
    const wind=Math.floor((((order*p/tau+(prior ? .375 : .125))%1)+1)%1*4)
    const drawn=organ.listen(field(p+(cut.rotate?1.13:0),common+(cut.common?1.7:0)),learn,cut)
    const mask=cut.replay??drawn
    let sound=0,n=0
    mask.forEach((v,i)=>{sound+=v*(i===wind?target:noise[i]);n+=v})
    let echo=n?field(mode==='scramble'?common:p,common):null
    if(learn&&mode==='own')tape.push([sound,echo])
    if(learn&&mode==='twin')[sound,echo]=tape[step++]
    const {side}=organ.hear(sound,learn,echo)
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
    seed=prior?73371:47317
    const organ=hatch(board,saved)
    const rows=Array.from({length:512},(_,j)=>episode(organ,tau*((j%64)+(prior ? .33 : .5))/64,rand()*tau,false,cut.masks?{replay:[0,1,2,3].map(i=>(cut.masks[(j*19+5)%64]>>i)&1)}:cut))
    const stats=[0,1,2,3].map(k=>rows.reduce((s,r)=>s+r[k],0))
    return {stats,masks:rows.slice(0,64).map(r=>r[4])}
  }
  const intact=test()
  assert.deepEqual(intact,test())
  assert.deepEqual(intact,test({common:true}))
  const result={order,mode,saved,trials,intact,cut:test({bud:true}),rotate:test({rotate:true}),shuffled:test({masks:intact.masks})}
  console.log(board.gene.seed,order,mode,saved.cells.map(c=>c.order),intact.stats,result.cut.stats)
  return result
}
if(process.argv[3]==='cross'){
  const parents=JSON.parse(readFileSync(dir+'/learning.json')).filter(r=>r.order===4&&r.mode==='normal')
  const rows=parents.map(({saved},i)=>{
    const start=[saved,{...saved,seed:(saved.seed+271829)>>>0}]
    return [0,1].map(k=>{
      const tape=[]
      return [run(boards[i],4,'own',8192,start[k],tape),run(boards[i],4,'twin',8192,start[1-k],tape)]
    })
  })
  writeFileSync(dir+'/cross.json',JSON.stringify(rows)+'\n')
  process.exit(0)
}
if(process.argv[3]==='rewire'){
  const parents=JSON.parse(readFileSync(dir+'/learning.json')).filter(r=>r.order===4&&r.mode==='normal')
  const rows=parents.map(({saved},i)=>{
    const tape=[]
    return ['before','own','twin'].map(m=>run(boards[i],4,m,m==='before'?0:8192,saved,tape))
  })
  writeFileSync(dir+'/rewire.json',JSON.stringify(rows)+'\n')
  process.exit(0)
}
const records=[]
for(const board of boards)for(const h of [2,3,4]){
  if(process.argv[3] && h!==+process.argv[3])continue
  records.push(run(board,h))
  if(h===4)for(const mode of ['deaf','scramble'])records.push(run(board,h,mode))
  writeFileSync(dir+'/learning'+(process.argv[3]??'')+'.json',JSON.stringify(records)+'\n')
}
