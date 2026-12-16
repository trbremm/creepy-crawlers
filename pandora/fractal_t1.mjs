import {createInterface} from 'node:readline';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create} from '../volumes/fractal.mjs';

import {predictor} from '../volumes/extrapolator.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const lines=createInterface({input:process.stdin})[Symbol.asyncIterator]();
async function receive(){return JSON.parse((await lines.next()).value);}
const {board,seed,ticks}=await receive();
const world=createTwin({parameters:{width:.30,height:.18,accelerationNoise:.01,velocityNoise:.001},
  seed,start:[.15,.09]});
let h=create(board),pulse=null,other;
const rows=[],tests=[];
let probes=[], frozen;
const due=new Set(), returns=[];
const lags=board.horizon?.spans.reduce((a,x)=>[...a,a.at(-1)+x],[1])??[];
for(let t=0;t<ticks;t++){
  const {acceleration}=world.observe();
  if(t===ticks/2){
    if(board.horizon) frozen=h.save();
    other=h;
    h=create(board,JSON.parse(JSON.stringify(h.save())));
  }
  if(pulse){
    const state=h.save(),zero=[0,0];
    probes=Object.entries(pulse.probes??{noPast:{...pulse.full,past:zero},noFuture:{...pulse.full,future:zero},
      rootsOnly:pulse.shallow,restored:pulse.full}).map(([name,input])=>({
        name,input,copy:create(board,state),peak:0
      }));
  }
  const decision=h.sense(acceleration,pulse?.full);
  if(other)assert.deepEqual(decision,other.sense(acceleration,pulse?.full));
  const [x,y]=decision.request;
  const allowed={speed:Math.min(.65,Math.hypot(x,y)),heading:Math.atan2(y,x)};
  const delivered=[Math.cos(allowed.heading)*allowed.speed,Math.sin(allowed.heading)*allowed.speed];
  const project=t>0 && t%board.tree.period===0;
  const result=h.commit(delivered,project||due.has(t));
  if(other){
    assert.deepEqual(result,other.commit(delivered,project||due.has(t)));
    if(t===ticks/2+26){assert.deepEqual(h.save(),other.save());other=null;}
  }
  for(const p of probes){
    const d=p.copy.sense(acceleration,p.input);
    p.request=d.request;
    p.input=null;
    p.copy.commit(delivered,false);
    p.peak=Math.max(p.peak,Math.hypot(d.request[0]-x,d.request[1]-y));
    if(p.name==='restored')assert.deepEqual(d,decision);
  }
  if(board.stem_modes&&probes.length){
    for(const name of ['ring','projected']){
      const base=probes.find(p=>p.name===name),shift=probes.find(p=>p.name===name+'Shift');
      base.phase=Math.max(base.phase??0,Math.hypot(...base.request.map((v,i)=>v-shift.request[i])));
    }
  }
  if(probes.length&&t%board.tree.period===4){
    tests.push(Object.fromEntries(probes.map(p=>[p.name,p.peak])));
    for(const p of probes)if(p.phase!==undefined)tests.at(-1)[p.name+'Phase']=p.phase;
    probes=[];
  }
  pulse=null;
  if(due.delete(t))returns.push([t,result.roots[0]]);
  if(project){
    for(const lag of lags)due.add(t+2*lag);
    const extra=board.horizon?{returns:returns.splice(0),history:rows.slice(-3*board.tree.period)
      .map(({t,acceleration,delivered})=>({t,acceleration,delivered}))}:{};
    if(board.seam)extra.current=acceleration;
    console.log(JSON.stringify({t,roots:result.roots,...extra}));
    pulse=await receive();
  }
  const after=world.interval(allowed,{},4);
  assert.deepEqual(after.command,allowed);
  rows.push({t,acceleration,...decision,delivered,forecast:result.forecast,back:result.back,position:after.position});
}
// An independent, frozen missing-moment probe. No hidden velocities, motor
// sequence, or target updates. Both directions assume the last visible command.
function gaps(){
  const f=predictor(board,frozen.live.field), b=predictor(board,frozen.reverse);
  function project(field,a,u,n,sign){
    let v=[0,0];
    for(let i=0;i<n;i++){
      const next=field.predict(a,v,u);
      v=v.map((x,j)=>x+sign*board.integration.dt*(sign>0?next:a)[j]);
      a=next;
    }
    return a;
  }
  return lags.map(lag=>{
    const pairs=[];
    for(let i=ticks/2+1;i+2*lag<ticks;i++){
      const left=rows[i].acceleration,right=rows[i+2*lag].acceleration,u=rows[i].delivered;
      const forward=project(f,left,u,lag,1),backward=project(b,right,u,lag,-1);
      pairs.push({i,left,right,forward,backward,target:rows[i+lag].acceleration});
    }
    return {lag,pairs};
  });
}
console.log(JSON.stringify({attempts,rows,tests,state:h.save(),...(board.horizon?{gaps:gaps(),frozen}:{})}));
