import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {Runner} from '../docs/bolt/recall/course.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {randomStream} from '../docs/bolt/recall/experience.js';

const weights=centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief));
const modes=['normal','direct','float32','noRelief','lengthFloor','noObservationLag','noCommandLag','ghost'];
const input=randomStream(76123);
const taps=Array.from({length:96},()=>[.16+1.68*input(),.16+1.18*input()]);
const median=v=>{const s=v.slice().sort((a,b)=>a-b);return (s[47]+s[48])/2;};
for(const mode of modes){
  let hits=0,maxError=0,wall=0,retreats=0,exits=0;
  const near=[],elapsed=[],entrySpeeds=[];
  for(const tap of taps){
    const runner=new Runner({...twin,...sensors,...motors,weights},mode!=='ghost');
    runner.calibrate=runner.learned;
    if(mode==='noObservationLag')runner.observations=[];
    if(mode==='noCommandLag')runner.queue=[];
    if(runner.learned){
      const recall=runner.recall, motor=recall.motor, step=motor.step.bind(motor);
      if(mode==='noRelief')motor.relief=null;
      motor.step=(pose,goal,previous)=>{
        const exact=[tap[0]+recall.write*Math.cos(pose.th),tap[1]+recall.write*Math.sin(pose.th)];
        maxError=Math.max(maxError,Math.hypot(goal[0]-exact[0],goal[1]-exact[1]));
        if(mode==='direct')goal=exact;
        if(mode==='float32')goal=goal.map(Math.fround);
        if(mode==='lengthFloor'){
          const dx=goal[0]-pose.pos[0],dy=goal[1]-pose.pos[1],r=Math.hypot(dx,dy);
          if(r>0&&r<0.10)goal=[pose.pos[0]+0.10*dx/r,pose.pos[1]+0.10*dy/r];
        }
        return step(pose,goal,previous);
      };
    }
    let spent=0,previousDistance=Infinity,retreated=false,exited=false;
    for(let i=0;i<750&&!runner.index;i++){
      const d=Math.hypot(...runner.ball.pos.map((v,k)=>v-tap[k]));
      if(d<.10){
        spent+=twin.dt;
        if(d>previousDistance+0.0001)retreated=true;
      }
      if(d>=.10&&previousDistance<.10)exited=true;
      previousDistance=d;
      runner.step([tap]);
    }
    retreats+=retreated;exits+=exited;hits+=runner.index;wall+=runner.hits;
    near.push(spent);elapsed.push(runner.time);
    entrySpeeds.push(runner.ball.speed);
  }
  console.log(mode,JSON.stringify({hits,wall,retreats,exits,medianSeconds:median(elapsed),medianInside10cm:median(near),medianFinalSpeed:median(entrySpeeds),maxError}));
}
