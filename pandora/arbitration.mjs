// Frozen pre-movement replay. No grade, world or look schedule enters.
import {readFileSync} from 'node:fs'
import {develop} from '../volumes/cajal_stop.mjs'
const {board, states, inputs} = JSON.parse(readFileSync(0,'utf8'))
const choices = [0,4,5,6]
function read(brain, input, delta, order=choices) {
  const x = input.slice()
  x[3] += delta
  brain.inspect(x)
  const {action, loads} = brain.choose(order, false)
  // Complete the frozen trial without a new observation when a look won.
  if(action===0) brain.choose([4,5,6], false)
  brain.finish(0, false)
  return [action, ...choices.map(k=>loads[k])]
}
const output = states.map((saved,i)=>{
  const brain=develop(board,saved)
  const reversed=choices.slice().reverse()
  const samples=inputs.map(x=>{
    const clean=read(brain,x,0)
    if(i>1) return clean[0]
    if(read(brain,x,0,reversed)[0]!==clean[0]) throw Error('natural tie')
    const rows=[-0.0001,0.0001,-0.01,0.01,-0.05,0.05].map(d=>read(brain,x,d))
    const after=read(brain,x,0)
    if(JSON.stringify(clean)!==JSON.stringify(after)) throw Error('residual')
    return [clean,...rows]
  })
  // Artificially place this frozen fork at a boundary. Never used to score utility.
  if(i>1) return samples
  const x = inputs.find((x,k)=>samples[k][0][0]===0 && x[3]===.25 &&
    read(brain,x,2.75)[0]!==0)
  if(!x) return {samples}
  let lo=0, hi=2.75
  for(let j=0;j<24;j++){
    const mid=(lo+hi)/2
    if(read(brain,x,mid)[0]===0) lo=mid
    else hi=mid
  }
  const scan=[-0.01,-0.0001,0,0.0001,0.01].map(d=>read(brain,x,lo+d))
  return {samples, boundary:{input:x,delta:lo,scan}}
})
// Exact symmetry fixture only. Erase every motor weight in a copy.
const flat=structuredClone(states[0])
flat.weights.forEach(row=>row.fill(0))
const tied=develop(board,flat)
output.push([read(tied,inputs[0],0),read(tied,inputs[0],0,choices.slice().reverse())])
console.log(JSON.stringify(output))
