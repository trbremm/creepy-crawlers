import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {events} from '../../volumes/event_sheet.mjs'

const boards=JSON.parse(readFileSync(0,'utf8'))
const candidates=boards.map(board=>({board,mode:'selected'}))
const collapse={board:boards[0],mode:'change'}
const empty=candidates[0]

function rows(seed,copy,counts,blocks){
  const out=[]
  for(let i=0;i<blocks;i++){
    const block=[]
    for(const cue of [0,1])for(const filler of [2,3])for(const count of counts){
      block.push({cue,filler,count,target:filler===copy?cue:Number(count>1)})
    }
    while(block.length){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0
      out.push(...block.splice((seed>>>8)%block.length,1))
    }
  }
  return out
}

function observe(b){
  return b.save().traces.flatMap(row=>[6,7,11,12].map(i=>row[i]))
}

function play({board,mode},data,state,clock=0,restart=false,samples=null){
  let b=events(board,mode,state)
  let right=0,passed=0
  const by=[0,0],admitted=[0,0],picks=[]
  for(const [i,{cue,filler,count,target}] of data.entries()){
    if(b.arrival(cue,!!state))passed++
    let t=0
    for(let n=0;n<count;n++){
      const gap=clock?1+(i+clock*3+n*5)%7:0
      for(let j=0;j<gap;j++)b.arrival(null,true)
      t+=gap+1
      if(b.arrival(filler,!!state)){admitted[filler-2]++;passed++}
      if(restart&&n===0)b=events(board,mode,JSON.parse(JSON.stringify(b.save())))
    }
    if(clock)for(;t<90;t++)b.arrival(null,true)
    if(b.arrival(5-filler,!!state))passed++
    if(samples)samples.push([observe(b),target])
    const pick=b.guess()
    picks.push(pick)
    if(pick===target){right++;by[filler-2]++}
    if(b.arrival(target,!!state))passed++
  }
  return {state:b.save(),score:{right,total:data.length,by,admitted,passed},picks}
}

// From one frozen state, require both the singleton and the longer
// answer. Long-only accuracy can be perfect for a constant guess.
function paired(c,state,copy,test){
  const hits={copy:[],count:[]}
  for(const filler of [2,3]){
    for(const cue of [0,1]){
      const b=events(c.board,c.mode,state)
      b.arrival(cue,true)
      b.arrival(filler,true)
      const shared=JSON.stringify(b.save())
      const guesses=[],states=[]
      for(let k=1;k<=8;k++){
        const fork=events(c.board,c.mode,JSON.parse(shared))
        for(let i=1;i<=7;i++)fork.arrival(i<k?filler:null,true)
        fork.arrival(5-filler,true)
        guesses.push(fork.guess())
        states.push(observe(fork))
      }
      const repeat=filler===copy
      test.push([repeat?"copy":"count",cue,states])
      const first=guesses[0]===(repeat?cue:0)
      hits[repeat?'copy':'count'].push({
        cue,guesses,both:guesses.slice(1).map(p=>Number(first&&p===(repeat?cue:1)))
      })
    }
  }
  return hits
}

function trial(seed,copy){
  const train=rows(seed,copy,[1,2,3],16)
  const validation=rows(seed+1,copy,[1,2,3],4)
  const fit=c=>play(c,train).state
  const table=candidates.map(c=>{
    const {score}=play(c,validation,fit(c))
    return {pair:c.board.inhibition??null,right:score.right,passed:score.passed}
  })
  const best=table.reduce((a,b)=>a.right>=b.right?a:b)
  // Minimize admissions only among forecasts with equal accuracy.
  const priced=table.filter(c=>c.right===best.right).reduce((a,b)=>a.passed<=b.passed?a:b)
  const chosen=candidates[table.indexOf(best)]
  const results={},probes={}
  for(const [name,c] of Object.entries({selected:chosen,pass:empty,collapse,cut:empty})){
    const state=fit(name==='cut'?chosen:c)
    const samples=[],test=[]
    play(name==='cut'?chosen:c,train,null,0,false,samples)
    probes[name]=[samples,test]
    const report={pairs:paired(c,state,copy,test)}
    for(const [label,counts] of Object.entries({familiar:[1,2,3],novel:[1,4,5,6],limit:[7,8]})){
      const exam=rows(seed+100,copy,counts,4)
      const a=play(c,exam,state,1)
      const b=play(c,exam,state,2,true)
      assert.deepEqual(a.picks,b.picks)
      assert.deepEqual(a.state,b.state)
      report[label]=a.score
    }
    results[name]=report
  }
  return {seed,copy,best,priced,table,results,probes}
}
console.log(JSON.stringify([11,29,47].flatMap(seed=>[2,3].map(copy=>trial(seed,copy)))))
