import {readFileSync} from 'node:fs';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {Runner} from '../docs/bolt/recall/course.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {VelocitySockets} from './velocity-motor-sockets.mjs';
export const horizon=JSON.parse(readFileSync(new URL('./results/bolt-shear-disk.json',import.meta.url))).horizon;
const ports={...twin,...sensors,...motors,weights:centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief))};
export function race(tap,side,event,mode,policy=null,calibrate=true,observe=null){
  const r=new Runner(ports,true);r.calibrate=calibrate;
  const d=()=>Math.hypot(...tap.map((v,i)=>v-r.ball.pos[i]));
  for(let t=0;event!=='fromLaunch' && t<750 && d()>.18;t++)r.step([tap]);
  if(r.index||(event!=='fromLaunch' && d()>.18))return null;
  const fork=[r.time,...r.ball.pos,...r.ball.velocity,...r.queue.flat()];
  if(event==='stop'){r.ball.velocity=[0,0];r.ball.rim=[0,0];r.ball.motors=[0,0];r.ball.yawRate=0;}
  if(event==='shove'){
    const a=Math.atan2(r.ball.velocity[1],r.ball.velocity[0])+Math.PI/2;
    for(const v of [r.ball.velocity,r.ball.rim]){v[0]+=.31*side*Math.cos(a);v[1]+=.31*side*Math.sin(a);}
  }
  let entered=false,left=false;
  function connect(){
    const volume=new VelocitySockets(ports.weights.centerField,mode,horizon,policy);
    if(mode!=='centroid')volume.face.read=()=>{throw Error('Forbidden centroid path');};
    const m=r.recall.motor,step=m.step.bind(m),capture=r.rig.capture.bind(r.rig);
    let sample;
    r.rig.capture=b=>{const packets=capture(b);sample=packets.find(p=>p.sensor==='accelerometer');return packets;};
    m.step=(pose,goal,prev)=>{if(observe)observe(pose);volume.sense(pose,sample);return volume.step(m,step,pose,goal,prev);};
  }
  connect();
  let ticks=0;
  for(;ticks<750&&!r.index;ticks++){
    if(d()<=.10)entered=true;
    if(entered&&d()>.10)left=true;
    const old=r.recall;
    r.step([tap]);
    if(old!==r.recall)connect();
  }
  return {fork,first:+(r.index&&!left),hit:r.index,walls:r.hits,time:ticks*.02};
}
