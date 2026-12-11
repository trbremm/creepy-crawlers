import { LiveRecall } from './live.js';
import { DriveCalibration } from './drive-calibration.js';

export const start = [0.50, 1.18];
export const gates = [[0.56,0.83], [0.93,0.52], [1.50,0.75], [1.43,1.15]];
export const patch = {x:0.87,y:0.66,rx:0.34,ry:0.29};
export const onIce = ([x,y]) => ((x-patch.x)/patch.rx)**2+((y-patch.y)/patch.ry)**2<=1;
const pose = b => ({pos:b.pos.slice(),th:b.th,velocity:b.velocity.slice(),yawRate:b.yawRate});
const distance = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1]);

export class Runner {
  constructor(ports, learned, response=[1,1]) {
    this.ports=ports;
    this.learned=learned;
    this.bodyResponse=[1,1];
    this.calibrate=false;
    this.tuner=new DriveCalibration(response);
    this.index=0;
    this.time=0;
    this.hits=0;
    this.swap=false;
    this.acquired=[0,0];
    this.checkpoint=start;
    this.respawn(start);
  }
  respawn(pos) {
    this.tuner.clearTransient();
    this.ball=new this.ports.RollingBall();
    this.ball.pos=pos.slice();
    this.queue=Array.from({length:4},()=>[0,0]);
    this.observations=Array.from({length:3},()=>pose(this.ball));
    this.command=[0,0];
    this.applied=[0,0];
    this.wait=0;
    this.path=[pos.slice()];
    if(this.learned){
      this.rig=new this.ports.SensorRig({noisy:true,seed:11});
      this.recall=new LiveRecall(new this.ports.MotorVolume(this.ports.weights,{delay:[60,80]}));
    }
  }
  step(course, manual) {
    if(this.index===course.length)return;
    this.time+=this.ports.dt;
    if(this.wait>0){
      if(--this.wait===0)this.respawn(this.checkpoint);
      return;
    }
    const b=this.ball;
    b.floor=onIce(b.pos)?this.ports.floors.slick:this.ports.floors.nominal;
    this.observations.push(pose(b));
    const observation=this.observations.shift();
    if(this.learned){
      const packets=this.rig.capture(b);
      this.recall.receive(packets);
      if(this.calibrate && !this.freezeCalibration)this.tuner.observe(packets);
      this.recall.swapped=this.swap;
      this.recall.acquired=this.acquired;
      this.command=this.recall.step(observation,course[this.index],this.command);
    }else this.command=manual.slice();
    this.queue.push(this.calibrate?this.tuner.issue(this.command):this.command);
    this.applied=this.queue.shift();
    this.tuner.applied(this.applied,this.ports.dt);
    b.step(...this.applied.map((v,i)=>v*this.bodyResponse[i]));
    if(distance(b.pos,this.path.at(-1))>0.008)this.path.push(b.pos.slice());
    if(b.hitWall){this.hits++;this.wait=30;}
    else if(distance(b.pos,course[this.index])<=0.105){
      this.checkpoint=course[this.index].slice();
      this.index++;
    }
  }
}

export function drive(forward, turn) {
  return [forward*175+turn*115, forward*175-turn*115].map(x=>Math.max(-255,Math.min(255,x)));
}
