import { forwardProjection, targetTolerance } from './target.js';
import { LiveRecall } from './live.js';
import { MotorEnergy } from './motor-energy.js';
import { DriveCalibration } from './drive-calibration.js';

export const stones = [[.50,.85],[1.13,1.04],[1.46,.49]];
export const stoneRadius=.082;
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
    this.energy=new MotorEnergy();
    this.pace=null;
    this.driveBudget=Infinity;
    this.hits=0;
    this.stones=[];
    this.contacts=0;
    this.rememberContact=true;
    this.blocked=new Map();
    this.swap=false;
    this.acquired=[0,0];
    this.frontHistory=null;
    this.approachGoal=null;
    this.approachSide=null;
    this.checkpoint=start;
    this.respawn(start);
  }
  respawn(pos) {
    this.axisGoal=null;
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
      this.recall=new LiveRecall(new this.ports.MotorVolume(this.ports.weights,{delay:[60,80]}),11,this.ports.anticipate);
    }
  }
  get reserve() { return Math.max(0,this.driveBudget-this.energy.driveJoules); }
  get outOfEnergy() { return this.reserve <= 1e-8; }
  finished(length) {
    return this.index===length || (this.outOfEnergy && (this.ball.hitWall ||
      (this.ball.speed<0.005 && this.ball.shellRate<0.15 && this.ball.motors.every(power=>Math.abs(power)<0.005))));
  }
  step(course, manual) {
    if(this.finished(course.length))return;
    this.time+=this.ports.dt;
    if(this.wait>0){
      this.energy.step([0,0],null,this.ports.dt);
      if(--this.wait===0)this.respawn(this.checkpoint);
      return;
    }
    const b=this.ball;
    b.floor=onIce(b.pos)?this.ports.floors.slick:this.ports.floors.nominal;
    this.observations.push(pose(b));
    const observation=this.observations.shift();
    const target=course[this.index];
    if(this.terrain){
      this.terrain.travel(observation.pos);
      if(this.mapTarget!==target){
        this.mapTarget=target;
        this.predicted=this.terrain.recall(observation.pos,target);
        if(this.predicted)this.detour=wayAround(observation.pos,this.predicted,target,1,this.ports.arena,this.terrain);
      }
    }
    const goal=this.detour ?? target;
    if(this.learned){
      if(this.approachGoal!==goal){
        this.approachGoal=goal;
        this.approachSide=forwardProjection(observation,goal)>=0?'ahead':'behind';
      }
      const packets=this.rig.capture(b);
      if(this.axis && this.axisGoal!==goal){
        this.axisGoal=goal;
        this.reverse=this.axis(observation,goal);
      }
      this.recall.receive(packets,this.axis && this.reverse);
      if(this.calibrate && !this.freezeCalibration)this.tuner.observe(packets);
      this.recall.swapped=this.swap;
      this.useFront=(this.approachSide==='ahead') !== Boolean(this.axis && this.reverse);
      this.recall.acquired=this.frontHistory && this.useFront ? this.frontHistory : this.acquired;
      this.command=this.recall.step(observation,goal,this.command,this.axis && this.reverse);
    }else this.command=manual ? manual.slice() : ghostPursuit(b,goal);
    const request=this.pace ? this.pace(this.command,observation,goal,this.energy.sample.driveWatts) : this.command;
    this.queue.push(this.calibrate?this.tuner.issue(request):request);
    this.applied=this.queue.shift();
    const scale=this.outOfEnergy ? 0 : this.energy.affordableScale(
      this.applied.map((v,i)=>v*this.bodyResponse[i]),b,this.ports.dt,this.driveBudget);
    this.applied=this.applied.map(value=>value*scale);
    this.tuner.applied(this.applied,this.ports.dt);
    const delivered=this.applied.map((v,i)=>v*this.bodyResponse[i]);
    this.energy.step(delivered,b,this.ports.dt);
    b.step(...delivered);
    if(distance(b.pos,this.path.at(-1))>0.008)this.path.push(b.pos.slice());
    const contact=this.stones.find(center=>distance(b.pos,center)<=stoneRadius+this.ports.arena.radius);
    if(contact){
      this.contacts++;
      this.terrain?.write(contact,true);
      b.hitWall=true;
      b.velocity=[0,0]; b.rim=[0,0]; b.motors=[0,0]; b.yawRate=0;
      // Both pilots reset to their last checkpoint. Only the memory
      // pilot retains the failed attempt at this stone for this target.
      if(this.learned && this.rememberContact){
        const attempts=(this.blocked.get(contact)??0)+1;
        this.blocked.set(contact,attempts);
        this.detour=wayAround(this.checkpoint,contact,target,attempts,this.ports.arena,this.terrain);
      }
    }
    if(b.hitWall){this.hits++;this.wait=30;}
    else if(this.detour && distance(b.pos,goal)<.055){
      this.detour=null;
    }
    else if(distance(b.pos,target)<=targetTolerance){
      this.blocked.clear();
      this.detour=null;
      this.checkpoint=target.slice();
      this.index++;
    }
  }
}

export function drive(forward, turn) {
  return [forward*175+turn*115, forward*175-turn*115].map(x=>Math.max(-255,Math.min(255,x)));
}

// Exact state provides the reference pilot's bearing and stopping feedback.
function ghostPursuit(ball,goal){
  const dx=goal[0]-ball.pos[0],dy=goal[1]-ball.pos[1];
  const bearing=Math.atan2(dy,dx)-ball.th;
  const angle=Math.atan2(Math.sin(bearing),Math.cos(bearing));
  const forward=ball.velocity[0]*Math.cos(ball.th)+ball.velocity[1]*Math.sin(ball.th);
  const targetSpeed=Math.min(0.31,1.8*Math.hypot(dx,dy))*Math.max(0,Math.cos(angle));
  const clamp=(v,max)=>Math.max(-max,Math.min(max,v));
  const thrust=clamp(0.60*targetSpeed+1.7*(targetSpeed-forward),0.65);
  const steer=clamp(0.8*angle-0.16*ball.yawRate,0.62);
  return [thrust+steer,thrust-steer].map(v=>Math.round(255*clamp(v,1)));
}

// Geometric scaffold. Contact supplies the centre, and the checkpoint
// and beacon define a line. Familiar ground gets up to 8 cm of preference, then alternate.
function wayAround(from,center,target,attempts,arena,terrain){
  const length=distance(from,target)||1;
  const normal=[(target[1]-from[1])/length,(from[0]-target[0])/length];
  const options=[1,-1].map(side=>center.map((v,i)=>Math.max(.09,
    Math.min((i ? arena.height : arena.width)-.09,v+.27*side*normal[i]))));
  const cost=p=>distance(from,p)+distance(p,target)-.08*(terrain?.familiarity(p)??0);
  options.sort((a,b)=>cost(a)-cost(b));
  return options[(attempts-1)%2];
}
