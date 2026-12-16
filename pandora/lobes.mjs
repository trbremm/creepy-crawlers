import {readFileSync} from 'node:fs';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {brain,tissueFactory} from '../volumes/lobes.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const {board,mode,seed,ticks,noise,probe}=JSON.parse(readFileSync(0,'utf8'));
const factory=tissueFactory(board.volume), drive=board.volume.body.drive;
const mirror=([x,y])=>[x,-y];
function senses({velocity,acceleration},ports){
  const v=velocity.map(x=>x/drive);
  const bank={zero:[0,0],velocity:v,acceleration:acceleration.map(x=>x/board.acceleration_scale),
    x:[v[0],0],y:[0,v[1]],mirror:mirror(v),reverse:v.map(x=>-x),double:mirror(mirror(v))};
  return ports.map(k=>bank[k]);
}
function run(ports,n){
  const parameters={width:.30,height:.18,velocityNoise:noise*.001,accelerationNoise:noise*.01};
  const world=createTwin({parameters,start:[.15,.09],seed});
  let h=brain(factory,board.count), other;
  const rows=[];
  for(let t=0;t<n;t++){
    const obs=world.observe(),inputs=senses(obs,ports);
    if(t===Math.floor(n/2)){
      other=h;
      h=brain(factory,board.count,JSON.parse(JSON.stringify(h.save())));
    }
    const ends=h.step(inputs);
    if(other){
      assert.deepEqual(ends,other.step(inputs));
      if(t===Math.floor(n/2)+11){assert.deepEqual(h.save(),other.save());other=null;}
    }
    const [x,y]=ends[0].map((v,i)=>drive*(v+(ends[1]?.[i]??v))/2);
    const requested=Math.hypot(x,y);
    if(!Number.isFinite(requested))throw Error('bad intent');
    const allowed=Math.min(.65,requested);
    const after=world.interval({speed:allowed,heading:Math.atan2(y,x)},{},4);
    rows.push([...after.position,...obs.velocity,...obs.acceleration,...ends[0],...(ends[1]??[0,0]),
      x,y,allowed,after.command.speed,after.command.heading,world.events().length]);
  }
  return rows;
}
if(probe){
  const h=brain(factory,32);
  const reference=probe.map(v=>h.step([v])[0]);
  const trial=ports=>run(ports,100).map(row=>row.slice(0,6).concat(row.slice(10)));
  assert.deepEqual(trial(['velocity','double']),trial(['velocity','velocity']));
  assert.deepEqual(trial(['velocity','mirror']),trial(['mirror','velocity']));
  assert.deepEqual(trial(['x','y']),trial(['y','x']));
  assert.deepEqual(mirror([1,2]),[1,-2]);
  console.log(JSON.stringify({reference,attempts}));
}else{
  const rows=run(board.routes[mode],ticks);
  console.log(JSON.stringify({rows,attempts}));
}
