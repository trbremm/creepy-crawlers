import {scentEye} from '../pillbug/lamina.mjs';
import {MotorEnergy} from './recall/motor-energy.js';

const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
const clip=(x,r)=>Math.max(-r,Math.min(r,x));
const average=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
const normalize=lux=>Math.min(1,lux/800);

// Opposite orders cancel the folded eye's steady response. Positive
// means the forward end of this axis was brighter.
export function contrast(front,back,mode){
  const a=normalize(front), b=normalize(back);
  if(mode==='direct')return 2.4*(a-b);
  return (scentEye(b)(a)-scentEye(a)(b))/2;
}

export class MovingEye {
  constructor(mode='eye',seed=11){
    this.mode=mode;
    this.seed=seed;
    this.samples=[];
    this.axes=[];
    this.scans=[];
    this.plan=this.search();
  }
  sense(packets){
    for(const {sensor,values} of packets){
      if(sensor==='light'){
        this.lux=values.lux;
        this.samples.push(this.lux);
        if(this.samples.length>6)this.samples.shift();
      }
      if(sensor==='compass'){
        const h=values.heading*Math.PI/180;
        this.rate=wrap(h-(this.heading??h))/.1;
        this.heading=h;
      }
    }
    return this.plan.next().value??[0,0];
  }
  *wait(ticks){
    for(let i=0;i<ticks;i++)yield [0,0];
  }
  *drive(ticks,power,stage){
    this.stage=stage;
    for(let i=0;i<ticks;i++)yield [power,power];
    yield* this.wait(90);
  }
  *turn(goal){
    this.stage='Turning';
    for(let i=0;i<175;i++){
      const error=wrap(goal-this.heading);
      if(Math.abs(error)<.045&&Math.abs(this.rate)<.55)break;
      const yaw=clip(160*error-32*this.rate,150);
      yield [yaw,-yaw];
    }
    yield* this.wait(30);
  }
  *sweep(){
    const power=this.mode==='still'?0:75;
    yield* this.drive(20,power,'Sampling ahead');
    const front=average(this.samples);
    let angle=this.heading;
    yield* this.drive(35,-power,'Sampling behind');
    const back=average(this.samples);
    if(this.mode==='scramble'){
      this.seed=(Math.imul(this.seed,1664525)+1013904223)>>>0;
      angle=this.seed/2**32*2*Math.PI;
    }
    const value=contrast(front,back,this.mode);
    this.axes.push({front,back,angle,value});
    yield* this.drive(20,power,'Returning to centre');
  }
  *search(){
    this.stage='Reading the room';
    yield* this.wait(40);
    while(this.scans.length<6){
      const lux=average(this.samples);
      if(lux>=535){this.stage='Bright patch';this.done=true;return;}
      this.axes=[];
      const base=this.heading;
      yield* this.sweep();
      yield* this.turn(base+Math.PI/2);
      yield* this.sweep();
      const sum=fn=>this.axes.reduce((s,a)=>s+a.value*fn(a.angle),0);
      const x=sum(Math.cos),y=sum(Math.sin);
      this.bearing=Math.hypot(x,y)>.012?Math.atan2(y,x):null;
      this.scans.push({axes:this.axes,bearing:this.bearing});
      if(this.bearing===null){
        this.stage='No reliable bearing';this.done=true;return;
      }
      yield* this.turn(this.bearing);
      yield* this.drive(lux>365?21:lux>230?32:48,75,'Following the light');
    }
    this.stage=average(this.samples)>=535?'Bright patch':'Survey limit';
    this.done=true;
  }
}

// Only the plant, display and evaluator have access to positions.
export function experiment(twin,sensors,{lamp=[1.49,.42],seed=11,mode='eye',magnet=false,noisy=true,heading=-Math.PI/2,offset=0,start=[1,.75]}={}){
  const ball=new twin.RollingBall(),rig=new sensors.SensorRig({lamp,seed,magnet,noisy});
  ball.pos=start.slice();ball.th=heading;
  const pilot=new MovingEye(mode,seed),energy=new MotorEnergy(),trail=[ball.pos];
  const run={pilot,energy,ball,lamp,trail,time:0,
    get done(){return pilot.done||ball.hitWall;},
    get miss(){return Math.hypot(ball.pos[0]-lamp[0],ball.pos[1]-lamp[1]);},
    step(){
      if(run.done)return;
      const inputs=rig.capture(ball).filter(p=>p.sensor==='light'||p.sensor==='compass')
        .map(p=>offset&&p.sensor==='compass'?{...p,values:{heading:(p.values.heading+offset)%360}}:p);
      const drive=pilot.sense(inputs);
      energy.step(drive,ball,twin.dt);
      ball.step(...drive);
      run.time+=twin.dt;
      if(Math.hypot(...ball.pos.map((v,i)=>v-trail.at(-1)[i]))>.008)trail.push(ball.pos);
      if(ball.hitWall)pilot.stage='Wall · stopped';
    }};
  return run;
}
