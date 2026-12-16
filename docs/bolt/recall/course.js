import { MidRoll, disturb } from './midroll.js';
import '../../catalog/twist.js';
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
    this.reflex=true;
    this.balance=true;
    this.slickTicks=0;
    this.blocked=new Map();
    this.swap=false;
    this.acquired=[0,0];
    this.frontHistory=null;
    this.approachGoal=null;
    this.approachSide=null;
    this.retries=0;
    this.contact=null;
    this.retreat=null;
    this.detour=null;
    this.contactTicks=0;
    this.respawn(start);
  }
  // Cold initialization for explicit resets and the matched-state probes.
  // Collision handling never calls this.
  respawn(pos){
    this.axisGoal=null;
    this.tuner.clearTransient();
    this.ball=new this.ports.RollingBall();
    this.ball.pos=pos.slice();
    this.queue=Array.from({length:4},()=>[0,0]);
    this.observations=Array.from({length:3},()=>pose(this.ball));
    this.command=[0,0];
    this.applied=[0,0];
    this.path=[pos.slice()];
    if(this.learned){
      this.midroll=new MidRoll();
      this.rig=new this.ports.SensorRig({noisy:true,seed:11});
      this.recall=new LiveRecall(new this.ports.MotorVolume(this.ports.weights,{delay:[60,80]}),11,this.ports.anticipate);
    }
  }
  disturb(kind,side=1){
    disturb(this.ball,kind,side);
    if(kind==='slip')this.slickTicks=22;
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
    const b=this.ball;
    b.floor=this.slickTicks>0 || onIce(b.pos)?this.ports.floors.slick:this.ports.floors.nominal;
    if(this.slickTicks>0)this.slickTicks--;
    this.observations.push(pose(b));
    const observation=this.observations.shift();
    const target=course[this.index];
    if(this.terrain){
      this.terrain.travel(observation.pos);
      if(this.mapTarget!==target){
        this.mapTarget=target;
        this.predicted=this.terrain.recall(observation.pos,target);
        if(this.predicted)this.detour=wayAround(observation.pos,this.predicted,target,this.ports.arena,this.terrain)[0];
      }
    }
    if(this.listening)this.listening.hear(this.vibration(b.pos,this.listening.tick*this.ports.dt),observation.pos);
    const goal=this.retreat ?? this.detour ?? target;
    let packets;
    if(this.learned){
      if(this.approachGoal!==goal){
        this.approachGoal=goal;
        this.approachSide=forwardProjection(observation,goal)>=0?'ahead':'behind';
      }
      packets=this.rig.capture(b);
      if(this.axis && this.axisGoal!==goal){
        this.axisGoal=goal;
        this.reverse=this.axis(observation,goal);
        if(this.feelings && goal===target && !this.outOfEnergy && this.lessonTarget!==target){
          this.lessonTarget=target;
          this.reverse=this.feelings.choose(observation,goal,this.reverse,this,this.learning);
        }
      }
      this.recall.receive(packets,this.axis && this.reverse);
      if(this.calibrate && !this.freezeCalibration)this.tuner.observe(packets);
      this.recall.swapped=this.swap;
      this.useFront=(this.approachSide==='ahead') !== Boolean(this.axis && this.reverse);
      this.recall.acquired=this.frontHistory && this.useFront ? this.frontHistory : this.acquired;
      this.command=this.recall.step(observation,goal,this.command,this.axis && this.reverse);
    }else this.command=manual ? manual.slice() : ghostPursuit(b,goal);
    this.selfMemory?.step();
    const eased=this.selfMemory?.ease(this.command,observation) ?? this.command;
    this.easing=eased!==this.command;
    const count=this.midroll?.count;
    const corrected=this.learned && this.balance ?
      this.midroll.step(eased,packets,observation) : eased;
    if(this.selfMemory && this.midroll.count!==count && !this.outOfEnergy){
      const left=corrected[0]-eased[0], right=corrected[1]-eased[1];
      this.selfMemory.request(observation.pos,(left+right)/2,(left-right)/2);
    }
    const request=this.pace ? this.pace(corrected,observation,goal,this.energy.sample.driveWatts) : corrected;
    this.queue.push(this.calibrate?this.tuner.issue(request):request);
    this.applied=this.queue.shift();
    const scale=this.outOfEnergy ? 0 : this.energy.affordableScale(
      this.applied.map((v,i)=>v*this.bodyResponse[i]),b,this.ports.dt,this.driveBudget);
    this.applied=this.applied.map(value=>value*scale);
    this.tuner.applied(this.applied,this.ports.dt);
    const delivered=this.applied.map((v,i)=>v*this.bodyResponse[i]);
    this.energy.step(delivered,b,this.ports.dt);
    b.step(...delivered);
    const wall=b.hitWall;
    // The standalone twin stops at a wall. Release its terminal latch
    // here so the next delivered command can push away from the boundary.
    b.hitWall=false;
    const radius=stoneRadius+this.ports.arena.radius;
    const contact=this.stones.find(center=>distance(b.pos,center)<=radius);
    if(contact){
      const d=distance(b.pos,contact);
      const n=b.pos.map((v,i)=>(v-contact[i])/d);
      // A glancing scrape transfers a fraction of tangential travel
      // into spin. Only the resulting gyro signal reaches MidRoll.
      const tangent=b.velocity[1]*n[0]-b.velocity[0]*n[1];
      if(this.contact!==contact && Math.abs(tangent)>.075){
        b.yawRate-=.45*tangent/this.ports.arena.radius;
      }
      // Hard surface: remove inward normal motion, retain tangential roll,
      // motor lag, angular momentum and the four in-flight commands.
      b.pos=contact.map((v,i)=>v+radius*n[i]);
      for(const v of [b.velocity,b.rim]){
        const inward=Math.min(0,v[0]*n[0]+v[1]*n[1]);
        for(let i=0;i<2;i++)v[i]-=inward*n[i];
      }
    }
    if(distance(b.pos,this.path.at(-1))>.008)this.path.push(b.pos.slice());
    if(wall && !this.atWall)this.hits++;
    this.atWall=wall;
    if(contact && this.contact!==contact){
      this.contacts++;
      this.hits++;
      this.contact=contact;
      this.retreat=null;
      this.retryField=this.learned ? new TWISTJS.NAngle('nangle_s1') : null;
      this.evidence=0;
      this.contactTicks=0;
      this.previousRange=distance(observation.pos,goal);
    }
    if(this.contact && distance(b.pos,this.contact)>radius+.025)this.contact=null;
    if(this.contact && this.reflex && !manual && !this.outOfEnergy){
      const range=distance(observation.pos,goal);
      const progress=Math.max(0,this.previousRange-range);
      this.previousRange=range;
      this.evidence=.9*this.evidence+.1*Math.max(0,1-progress/.002);
      this.contactTicks++;
      // The bug's delayed want x lack-of-progress twist. The ghost
      // uses the scalar evidence directly as its reference.
      this.urge=this.learned ? TWISTJS.turn([this.contactTicks>1?1:0,0],
        this.retryField.step(this.evidence))[0] : this.evidence;
      if(this.urge>=.5 && (!this.retreat || this.contactTicks>45)){
        this.retry(target,this.contact);
        const away=forwardProjection(observation,this.retreat);
        this.selfMemory?.request(observation.pos,away,0);
      }
    }
    const arrived=distance(b.pos,target)<=targetTolerance;
    if(this.feelings && (arrived||this.outOfEnergy||this.retreat||this.detour))
      this.feelings.settle(this,arrived);
    if(arrived){
      this.blocked.clear();
      this.retreat=this.detour=this.contact=null;
      this.index++;
      this.listening?.advance(this.index);
    }else if(this.retreat && distance(b.pos,this.retreat)<.045){
      this.retreat=null;
    }else if(!this.retreat && this.detour && distance(b.pos,this.detour)<.055){
      this.detour=null;
    }
  }
  retry(target,center){
    const from=this.ball.pos;
    const last=this.rememberContact && this.blocked.get(center);
    this.terrain?.write(center,true);
    this.retries++;
    this.contactTicks=0;
    const d=distance(from,center);
    const arena=this.ports.arena;
    this.retreat=from.map((v,i)=>Math.max(.06,Math.min((i?arena.height:arena.width)-.06,
      v+.13*(v-center[i])/d)));
    // Keep the side decision in the same frame across repeat encounters.
    const options=last || wayAround(this.retreat,center,target,arena,this.terrain);
    this.detour=options[0];
    if(this.rememberContact)this.blocked.set(center,[options[1],options[0]]);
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

// Geometric scaffold. Contact supplies the centre, and the approach
// and beacon define a line. Familiar ground gets up to 8 cm of preference, then alternate.
function wayAround(from,center,target,arena,terrain){
  const length=distance(from,target)||1;
  const normal=[(target[1]-from[1])/length,(from[0]-target[0])/length];
  const options=[1,-1].map(side=>center.map((v,i)=>Math.max(.09,
    Math.min((i ? arena.height : arena.width)-.09,v+.27*side*normal[i]))));
  const cost=p=>distance(from,p)+distance(p,target)-.08*(terrain?.familiarity(p)??0);
  options.sort((a,b)=>cost(a)-cost(b));
  return options;
}
