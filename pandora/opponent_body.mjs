// Isolated rolling-body process. No observations of the phase condition or the teacher.
import {createInterface} from 'node:readline';
import {createTwin} from '../docs/sphero/twin.mjs';
import {field} from '../docs/frankenbolt/tissue.mjs';
import net from 'node:net';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
let worlds,part,drive;
function start(){
  return {body:createTwin({parameters:{width:100,height:100,observeEvery:20},start:[50,50]}),
    phase:0,expected:0,last:0,activity:Array(part.weights.n).fill(0)};
}
function act(h,pull,hold){
  const before=h.body.observe();
  const speed=Math.hypot(...before.velocity);
  const mismatch=Math.max(0,Math.min(1,(h.expected-speed-.012)/Math.max(.025,h.expected)));
  const dose=Math.max(0,mismatch-h.last);
  h.last=mismatch;
  h.phase+=.1*(.35+Math.tanh(Math.hypot(...before.acceleration)*.25));
  const unit=[Math.cos(h.phase),Math.sin(h.phase)];
  let intent;
  for(let i=0;i<2;i++){
    const result=field(part,h.activity,unit.map(v=>v*drive),unit.map(v=>v*pull));
    h.activity=result.next;intent=result.arrow;
  }
  const requested=Math.hypot(...intent), allowed=Math.min(.65,requested);
  if(!Number.isFinite(requested))throw Error('Bad intent');
  h.expected+=(allowed-h.expected)*(1-Math.exp(-.1/.21));
  const next=h.body.interval({speed:allowed,heading:Math.atan2(intent[1],intent[0])},{restrained:hold},20);
  return [dose,requested,allowed,Math.hypot(...next.velocity),...next.position];
}
for await(const line of createInterface({input:process.stdin})){
  const r=JSON.parse(line);
  if(r.part){part=r.part;drive=r.drive;}
  if(r.reset)worlds=Array.from({length:r.reset},start);
  for(const i of r.clearActivity??[]){
    const h=worlds[i];
    h.activity.fill(0);
    h.phase=h.expected=h.last=0;
  }
  console.log(JSON.stringify(r.pull?worlds.map((h,i)=>act(h,r.pull[i],r.hold[i])):{attempts}));
}
