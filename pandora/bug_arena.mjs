// Physics and measurement only. No target, training rule or reward here.
import {createRequire} from "node:module"
import {recallingBug} from "../volumes/recalling_bug.mjs"
const require=createRequire(import.meta.url)
require("../walk/web/sim.js")
const V=require("../walk/web/vbug.js")
V.load(require("../walk/web/vbug_parts.json"))
const B=require("../walk/web/seebug.js")
B.load(require("../walk/web/seebug_parts.json"))

export function run(board,initial,{stream,cue,arm="live",food,start,ticks=100,resume,checkpoint=false}){
  const {kind,segments}=board.gene.insect
  const original=arm==="original"?new B.Brain(kind,segments):null
  const bug=original??recallingBug(B,board,resume?.memory??initial,resume?.brain)
  const e=new V.VMilli(segments)
  e.reset(start)
  if(resume)Object.assign(e,resume.body)
  const trace=[]
  for(let i=0;i<ticks;i++){
    const eye=bug.eyes(e.head(),e.th,food)
    const observation=stream[i]??null
    const question=i<stream.length?null:cue
    const action=original?{commands:original.step(eye,e.a,e.h),reply:[null,null,null],
      join:0,steer:original.s_prev[0],cord:original.sseg[0]}:
      bug.step(eye,e.a,e.h,observation,question,arm)
    const requested=action.commands.flat()
    const allowed=requested.map(v=>Math.max(-1,Math.min(1,v)))
    const delivered=arm==="motorCut"?allowed.map(()=>0):allowed
    e.step(action.commands.map((v,k)=>delivered.slice(2*k,2*k+2)))
    trace.push({head:e.head(),heading:e.th,eye,requested,allowed,delivered,
                steer:action.steer,cord:action.cord,join:action.join,reply:action.reply})
  }
  const state=checkpoint?{...bug.save(),body:Object.fromEntries(
    ["a","h","pos","th","t","belly","q"].map(k=>[k,e[k]]))}:undefined
  return {trace,state}
}
