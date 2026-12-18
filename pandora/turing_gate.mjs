import net from 'node:net'
import {readFileSync} from 'node:fs'
import {pupil,school} from '../volumes/turing_gate.mjs'
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error('offline')}
const {board,lessons,episodes,state,arm,weights,saved,scales,block,onlyRecall}=JSON.parse(readFileSync(0,'utf8'))
function run(){
  if(lessons){
    if(arm==='local' || arm==='uncalibrated'){
      const scales=board.brain.edges.map(()=>board.gene.contact.initial_scale)
      if(arm==='local'){
        const b=pupil(board,weights,undefined,{scales,learn:true})
        for(const e of lessons)b.run(e)
      }
      const b=pupil(board,weights,undefined,{scales})
      for(const e of lessons)b.run(e,true)
      return {weights,scales,saved:b.save()}
    }
    if(arm==='fit'){
      const b=pupil(board,weights)
      for(const e of lessons)b.run(e,true)
      return {weights,saved:b.save()}
    }
    return school(board,lessons,arm==='scramble')
  }
  if(arm==='block'){
    return episodes.map(e=>pupil(board,state.weights,state.saved,{block,onlyRecall}).run(e))
  }
  if(arm==='resume'){
    const b=pupil(board,weights,saved,{scales})
    const replies=b.run(episodes[0])
    return {replies,saved:b.save()}
  }
  const results=episodes.map(e=>{
    const tape=[]
    const b=pupil(board,state.weights,state.saved,{record:tape,scales:state.scales})
    b.run({...e,count:0})
    const before=b.save()
    const rest={reset:false,observations:[],delay:0,count:e.count}
    const replies=b.run(rest)
    const frozen=pupil(board,state.weights,before,{scales:state.scales}).run(rest,false,true)
    return {replies,frozen,before,tape,rest}
  })
  return results.map(({replies,frozen,before,tape,rest},i)=>{
    const donor=results[(i+1)%results.length]
    const swap=structuredClone(before)
    swap.field.load=donor.before.field.load
    const graft=pupil(board,state.weights,swap,{scales:state.scales}).run(rest)
    const replay=pupil(board,state.weights,state.saved,{donor:donor.tape,scales:state.scales}).run(episodes[i])
    const events=[0,0,0]
    for(let j=0;j<tape.length;j++){
      const old=tape[j-27]??0, now=tape[j]
      if(old!==now)events[old===0?0:now===0?2:1]++
    }
    return {replies,frozen,graft,replay,events,
            contacts:before.field.load.filter((_,k)=>board.brain.edges[k][3]),
            different:tape.some((v,j)=>v!==donor.tape[j])}
  })
}
console.log(JSON.stringify(run()))
