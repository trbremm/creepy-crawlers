// Same frozen Mendel board, same Voice learner. Only initial trial slots differ.
import {hatch} from '../volumes/kraken_fringe.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import {Socket} from 'node:net'
import assert from 'node:assert/strict'
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')}
const read=file=>JSON.parse(readFileSync(file))
const i=Number(process.argv[2])
const board=read('kraken/results/moire-v1/boards.json')[i]
const history=read('kraken/results/moire-v1/learning.json').filter(r=>r.mode==='normal')
const path='kraken/results/k19/bank'+i+'.json'
const tau=2*Math.PI
const field=(p,c)=>[Math.cos(c+p),Math.sin(c+p),Math.cos(c),Math.sin(c)]
const bytes=s=>Buffer.byteLength(JSON.stringify(s))
function newborn(bank){
  const s=hatch(board).save()
  if(bank)for(const cell of s.cells)
    cell.trials=Array.from({length:4},()=>({age:0,p:[0,0]}))
  return s
}

// Reproduce the original moire.mjs training and held-out exam streams.
function stream(order,learn,fine=false){
  let seed=learn?board.gene.seed+12341:(fine?57841:47317)
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  return (pupil,j,cut=false)=>{
    const p=fine?tau*(j+.5)/512:tau*(learn?Math.floor(rand()*64):j%64+.5)/64
    const c=rand()*tau
    const target=rand()<.5?-1:1
    const noise=Array.from({length:4},()=>rand()<.5?-1:1)
    const wind=Math.floor((((order*p/tau+.125)%1)+1)%1*4)
    noise[wind]=target
    const waves=field(p,c)
    const mask=pupil.listen(waves,learn,{bud:cut})
    const sound=mask.reduce((v,b,k)=>v+b*noise[k],0)
    const n=mask.reduce((a,b)=>a+b,0)
    const {side}=pupil.hear(sound,learn,n?waves:null)
    const correct=+(side===target)
    const net=correct-.075*n
    pupil.finish(net,learn)
    return [correct,n,net,mask[wind],mask.reduce((a,b,k)=>a+b*2**k,0)]
  }
}

function exam(order,saved,cut=false,fine=false){
  const pupil=hatch(board,saved), next=stream(order,false,fine)
  const rows=Array.from({length:512},(_,j)=>next(pupil,j,cut))
  assert.deepEqual(pupil.save(),saved)
  return {stats:[0,1,2,3].map(k=>rows.reduce((s,r)=>s+r[k],0)),
          masks:rows.slice(0,fine?512:64).map(r=>r[4])}
}

function train(order,bank,timing,snapshots){
  const start=newborn(bank),pupil=hatch(board,start,timing),next=stream(order,true)
  const trials=[]
  const cpu=process.cpuUsage()
  for(let j=0;j<12288;j++){
    if(snapshots && (j===12032||j===12287))snapshots[j]=pupil.save()
    const [hit,n]=next(pupil,j)
    if(j%512===0)trials.push([j,0,0])
    trials.at(-1)[1]+=hit
    trials.at(-1)[2]+=n
  }
  const elapsed=process.cpuUsage(cpu)
  const saved=pupil.save()
  const updates=saved.cells.flatMap(c=>c.trials).reduce((s,t)=>s+t.age,0)
  return {order,bank,trials,saved,updates,startBytes:bytes(start),endBytes:bytes(saved),
    cpuMicros:elapsed.user+elapsed.system,intact:exam(order,saved),cut:exam(order,saved,true)}
}

function verify(row){
  const {order,bank,saved,trials,intact,cut,updates}=row
  assert.deepEqual(intact,exam(order,saved))
  assert.deepEqual(cut,exam(order,saved,true))
  const openings=trials.reduce((s,t)=>s+t[2],0)
  if(bank)assert.equal(updates,4*openings)
  else{
    const old=history[i*3+order-2]
    for(const k of ['trials','saved','intact','cut'])assert.deepEqual(row[k],old[k])
  }
  console.log(board.gene.seed,order,bank,openings,updates,intact.stats.slice(0,2),
    cut.stats.slice(0,2),saved.cells.map(c=>c.order))
}

function onset(){
  const controls=read(path)
  const out=[]
  for(const order of [2,3]){
    for(const [name,timing] of Object.entries({
      staged:{stagedSlots:true}, immediate:{}, delayed:{minimumReturns:896}
    })){
      const snapshots={}
      const {cpuMicros,...row}=train(order,true,timing,order===2?snapshots:null)
      const earlier=Object.entries(snapshots).map(([age,saved])=>({
        age:Number(age),orders:saved.cells.map(c=>c.order),
        net:exam(order,saved).stats[2],fine:exam(order,saved,false,true).stats[2]
      }))
      if(name!=='delayed'){
        const old=controls.find(r=>r.order===order && r.bank===(name==='immediate'))
        for(const key of ['saved','trials','updates','intact','cut','endBytes'])
          assert.deepEqual(row[key],old[key])
      }
      out.push({...row,name,earlier,fine:exam(order,row.saved,false,true)})
    }
  }
  return out
}

if(process.argv[3]==='onset'||process.argv[3]==='onset-verify'){
  const file='kraken/results/k19/onset'+i+'.json'
  if(process.argv[3]==='onset'){
    const rows=onset()
    writeFileSync(file,JSON.stringify(rows)+'\n')
  }
  else{
    const rows=read(file)
    for(const row of rows){
      assert.deepEqual(row.intact,exam(row.order,row.saved))
      assert.deepEqual(row.fine,exam(row.order,row.saved,false,true))
    }
    assert.deepEqual(rows,onset())
    console.log("onset restart and retraining verified",i)
  }
}else if(process.argv[3]==='verify'){
  const rows=read(path)
  assert.deepEqual(rows.map(r=>[r.order,r.bank]).sort(),
    [2,3,4].flatMap(o=>[[o,false],[o,true]]).sort())
  rows.forEach(verify)
  for(const {order,bank,saved} of rows){
    const r=exam(order,saved,false,true)
    assert.deepEqual(r,exam(order,saved,false,true))
    console.log("fine",board.gene.seed,order,bank,r.stats[0],r.stats[1],r.stats[2].toFixed(3))
  }
}else{
  const rows=[]
  for(const order of [2,3,4])for(const bank of (i+order)%2?[true,false]:[false,true]){
    const row=train(order,bank)
    verify(row)
    rows.push(row)
  }
  if(process.argv[3]==='repeat'){
    const stable=({cpuMicros,...rest})=>rest
    assert.deepEqual(rows.map(stable),read(path).map(stable))
    console.log("repeat identical except CPU",i)
  }else writeFileSync(path,JSON.stringify(rows)+'\n')
}
