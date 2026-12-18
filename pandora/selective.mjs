import net from "node:net"
import {readFileSync} from "node:fs"
import {selective} from "../volumes/selective.mjs"
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("offline")}
const {board,saved,lessons,protect,trials,episode,tiles}=JSON.parse(readFileSync(0,"utf8"))
const b=selective(board,saved)
const cold=s=>selective(board,JSON.parse(JSON.stringify(s)))
const same=(a,c)=>JSON.stringify(a)===JSON.stringify(c)
function trial({stream,extra,cues,shifted}){
  b.reset()
  stream.forEach(b.observe)
  const prior=b.save()
  const answers=cues.map(c=>b.ask(c))
  const swapped=cues.map(c=>b.ask(c,{swap:true}))
  const disconnected=cues.map(c=>b.ask(c,{disconnect:true}))
  const cut=cues.map(c=>b.ask(c,{cut:true}))
  const stable=same(prior,b.save())
  const twin=cold(prior)
  b.observe(extra)
  twin.observe(extra)
  const post=b.save(), restart=cold(post)
  const after=shifted.map(c=>b.ask(c))
  const untouched=shifted.map(c=>twin.ask(c))
  const resumed=shifted.map(c=>restart.ask(c))
  const intact=stable&&[b,twin,restart].every(p=>same(post,p.save()))
  return {answers,swapped,cut,disconnected,after,untouched,resumed,intact,tiles:prior.tiles.length}
}
function run(){
  if(lessons)return {fit:b.teach(lessons,protect),saved:b.save()}
  if(tiles)return tiles.map(({stream,cues})=>{
    b.reset()
    stream.forEach(b.observe)
    return cues.map(c=>b.ask(c))
  })
  if(trials)return trials.map(trial)
  const {stream,cues,cut,swap}=episode
  stream.forEach(b.observe)
  return {answers:cues.map(c=>b.ask(c,{cut,swap})),saved:b.save()}
}
console.log(JSON.stringify(run()))
