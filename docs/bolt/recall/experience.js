import { targetTolerance } from './target.js';
import { LiveRecall } from './live.js';

export function randomStream(seed) {
  return () => {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return (seed+0.5)/2**32;
  };
}

// A local perturbation leaves a signed trace at the socket that emitted it.
// Following a quiet delay, the same scalar consequence reaches both sockets.
export class PlasticWrites {
  constructor(decay=0.94) {
    this.decay=decay;
    this.trace=[0,0];
  }
  tick(activity, variation) {
    for(let i=0;i<2;i++)
      this.trace[i]=this.decay*this.trace[i]+(1-this.decay)*activity[i]*variation[i];
  }
  quiet(ticks) {
    this.trace=this.trace.map(v=>v*this.decay**ticks);
  }
  reinforce(writes, difference, rate) {
    return writes.map((v,i)=>Math.max(-0.3,Math.min(0.3,v+rate*difference*this.trace[i])));
  }
}

// The clock retains the cost of waiting. The second site integrates the
// clock-modulated alignment sensed during a 300 ms encounter.
export class Satisfaction {
  constructor({time,offset}) {
    this.retention=Math.exp(-time*0.02);
    this.offset=offset;
    this.clock=1;
    this.value=0;
    this.samples=0;
  }
  tick(distance) {
    this.clock*=this.retention;
    if(this.samples || distance<=targetTolerance) {
      this.value+=this.clock*Math.exp(-this.offset*(distance/targetTolerance)**2);
      this.samples++;
    }
  }
}

export function approachScene(random,side) {
  const bearing=(side==='ahead'?0:Math.PI)+(random()-0.5)*1.2;
  const heading=random()*2*Math.PI;
  const range=0.24+0.34*random();
  return {heading,goal:[1+range*Math.cos(heading+bearing),0.75+range*Math.sin(heading+bearing)],
    slick:random()<0.5,noise:Math.floor(random()*2**31)};
}

export function approach(ports,scene,writes,variation,school,record,reaction) {
  const ball=new ports.RollingBall(scene.slick?ports.floors.slick:ports.floors.nominal);
  ball.pos=[1,0.75];ball.th=scene.heading;
  const motor=new ports.MotorVolume(ports.weights,{delay:[60,80]});
  const recall=new LiveRecall(motor,11,ports.anticipate);
  const outcomes=recall.outcomes.slice();
  const setWrites=values=>{
    recall.outcomes=outcomes.map((v,i)=>v+values[i]+school.explore*variation[i]);
  };
  setWrites(writes);
  const rig=new ports.SensorRig({noisy:true,seed:scene.noise});
  const observe=()=>({pos:ball.pos.slice(),th:ball.th,velocity:ball.velocity.slice(),yawRate:ball.yawRate});
  const observations=Array.from({length:3},observe),queue=Array.from({length:4},()=>[0,0]);
  const trace=new PlasticWrites(school.decay),feel=new Satisfaction(school);
  let command=[0,0], firstCommand, entry=null, squared=0,steps=0;
  for(let tick=0;tick<=415;tick++){
    observations.push(observe());
    const pose=observations.shift();
    const distance=Math.hypot(pose.pos[0]-scene.goal[0],pose.pos[1]-scene.goal[1]);
    feel.tick(distance);
    if(feel.samples===1)entry=tick;
    if(feel.samples)squared+=distance**2;
    if(feel.samples===16 || (tick>=400 && entry===null))break;
    recall.receive(rig.capture(ball));
    trace.tick(recall.activity,variation);
    if(reaction) {
      const dx=scene.goal[0]-pose.pos[0], dy=scene.goal[1]-pose.pos[1];
      const forward=distance>0 ? (dx*Math.cos(pose.th)+dy*Math.sin(pose.th))/distance : 0;
      const response=reaction({forward,beacon:distance>0});
      setWrites(response.writes);
      command=response.want ? recall.step(pose,scene.goal,command) : [0,0];
    } else {
      command=recall.step(pose,scene.goal,command);
    }
    firstCommand??=command.slice();
    queue.push(command);
    ball.step(...queue.shift());steps++;
    if(record)record.push([...command,...ball.pos,ball.th]);
    if(ball.hitWall)break;
  }
  trace.quiet(5);
  const hit=feel.samples===16;
  return {score:hit?feel.value/16:0, seconds:hit?entry*ports.dt:8,
    miss:!hit,rms:hit?Math.sqrt(squared/16):null,trace:trace.trace,firstCommand,
    end:ball.pos.slice(),steps};
}

export function lesson(ports,scene,writes,random,school,feedback) {
  const variation=[0,1].map(()=>random()<0.5?-1:1);
  const plus=approach(ports,scene,writes,variation,school);
  const minus=approach(ports,scene,writes,variation.map(v=>-v),school);
  const difference=plus.score-minus.score;
  const local=new PlasticWrites(school.decay);
  local.trace=plus.trace.map((v,i)=>(v-minus.trace[i])/2);
  return {writes:local.reinforce(writes,feedback??difference,school.rate),difference};
}

// One lived approach yields one receipt. The moving baseline uses only
// earlier receipts and is never needed to recall a memory.
export function practiceOnce(ports,scene,writes,baseline,random,school) {
  const variation=[0,1].map(()=>random()<0.5?-1:1);
  const run=approach(ports,scene,writes,variation,school);
  const link=new PlasticWrites(school.decay);
  link.trace=run.trace;
  const surprise=run.score-baseline;
  return {writes:link.reinforce(writes,surprise,school.rate),baseline:baseline+0.12*surprise};
}
