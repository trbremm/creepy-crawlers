// No training examples or expected answers enter this process.
import net from "node:net"
import {readFileSync} from "node:fs"
import {develop} from "../volumes/return_seams.mjs"
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("offline")}
const {board,links,streams,protect,lessons}=JSON.parse(readFileSync(0,"utf8"))
function freeze(b){
  const s=b.save()
  if(s.practice || s.field.x.some(Boolean) || s.field.v.some(Boolean))
    throw Error("nonisolated pupil")
  return JSON.stringify(s.field)
}
function twin(stream,erode){
  const pupil=develop(board)
  const blank=pupil.save()
  blank.links=links
  if(protect!=null)blank.protect=protect
  const a=develop(board,blank), b=develop(board,blank)
  for(const s of stream.slice(0,-1)){a.observe(s);b.observe(s)}
  const before=freeze(a)
  // Prefix replies are discarded. Match the three sensing steps on b.
  for(let i=0;i<3;i++){a.recall(false,false,erode);b.wait()}
  const prefix=before===freeze(a) && before===freeze(b)
  a.observe(stream.at(-1));b.observe(stream.at(-1))
  const written=freeze(a), same=written===freeze(b)
  // Fork before any post-edit reply so cut and intact probes start together.
  const muted=develop(board,JSON.parse(JSON.stringify(a.save())))
  const cutFirst=muted.recall(true,false,erode)
  const cutStable=written===freeze(muted)
  const first=a.recall(false,false,erode), silent=b.recall()
  const stable=written===freeze(a)
  for(let i=0;i<17;i++)a.wait()
  const again=a.recall(false,false,erode)
  const after=freeze(a)
  const cold=develop(board,JSON.parse(JSON.stringify(a.save())))
  const restart=cold.recall(false,false,erode)
  const intact=stable && after===written && freeze(cold)===written
  return {prefix,same,intact,cutFirst,cutStable,first,silent,again,restart,cut:cold.recall(true)}
}
if(lessons){
  const blank=develop(board).save()
  const b=develop(board,{...blank,links,protect:false})
  const errors=b.schoolGate(lessons)
  console.log(JSON.stringify({errors,protect:b.save().protect}))
}else console.log(JSON.stringify(streams.map(s=>[twin(s,false),twin(s,true)])))
