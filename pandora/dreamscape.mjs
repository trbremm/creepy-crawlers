import {createTwin} from '../docs/sphero/twin.mjs';
import {course, createPillbug} from '../docs/pillbug/sim.mjs';
import {grownHead} from '../docs/pillbug/grown.mjs';
import L from '../kraken/lab.cjs';

const floors = ['smooth','mixed','gravel','hills','ramp','stones'];
const rooms = ['still','sand','crosswind','checker','gusts','dusk'];
const {cos,sin,hypot,PI} = Math;

export function roll(brain, prior, seed, index) {
  const phase = seed * 2.39996323;
  const room = rooms[index % rooms.length];
  const world = createTwin({seed, parameters:{width:.30,height:.23,observeEvery:20,
    motorTau:.14+.035*(seed%5),rollingDrag:.15+.1*(seed%4),restitution:.15+.1*(seed%6)},
    start:prior?.sample.position ?? [.15+.09*cos(phase),.115+.063*sin(phase)],
    velocity:prior?.sample.velocity});
  let sample = prior?.sample ?? world.observe(), applied = prior?.applied ?? [0,0];
  let tick = prior?.tick ?? 0, distance=0, stalled=0, error=0, baseline=0, scores=0;
  const cells=new Set();
  for(let k=0;k<180;k++,tick++){
    const {position:[x,y],velocity,acceleration}=sample;
    const a=phase+k/10;
    const light=room==='dusk'? 5+500*Math.exp(-300*((x-.15-.1*cos(a))**2+(y-.115)**2)):35;
    const intent=brain.sense({t:tick/10,velocity,light,ports:{
      velocity,acceleration,speed:[hypot(...velocity)],applied_roll:applied}});
    if(intent.aster?.error!=null){
      error+=intent.aster.error;
      baseline+=intent.aster.baseline;
      scores++;
    }
    const speed=Math.min(20,Math.round(intent.speed*936))/936;
    const heading=Math.round(intent.heading*180/PI)*PI/180;
    applied=[speed*cos(heading),speed*sin(heading)];
    const surfaceDrag=room==='sand'?4:room==='checker'&&sin(60*x)*cos(60*y)>0?6:0;
    const surfaceAcceleration=room==='crosswind'?[.08*cos(a),.08*sin(a)]:
      room==='gusts'&&sin(2*a)>.55?[.22*cos(phase),.22*sin(phase)]:[0,0];
    sample=world.interval({speed,heading},{surfaceDrag,surfaceAcceleration},20);
    const [u,v]=sample.position;
    const d=hypot(u-x,v-y);
    distance+=d;
    if(speed && d<.001)stalled++;
    cells.add(Math.floor(u/.04)+','+Math.floor(v/.04));
  }
  const memory=brain.save();
  if(memory.aster && memory.aster.writes!==tick-1)throw Error('missing Aster writes');
  return {state:{memory,sample,applied,tick}, stats:{room,distance,stalled,cells:cells.size,
    writes:memory.aster?.writes,forecast:scores?Math.sqrt(error/scores):null,
    baseline:scores?Math.sqrt(baseline/scores):null}};
}

function land(memory,seed,index,density){
  const room=floors[index%6], brain=grownHead({memory:memory??null});
  const bug=createPillbug({world:course(room,seed),seed:1,density,rollCost:'motor',legClimb:true,brain});
  let s=bug.snapshot();
  while(s.arrivedAt===null && s.time<90){bug.step();s=bug.snapshot();}
  return {state:brain.memory(),stats:{room,arrival:s.arrivedAt,energy:s.energy}};
}

export function round(grow,{boards,states,index,seed}){
  const next={},stats={};
  function keep(id,{state,stats:row}){
    if(!state)throw Error('missing checkpoint '+id);
    next[id]=state;
    stats[id]=row;
  }
  for(const [id,board] of Object.entries(boards)){
    keep(id,roll(grow(id,board,states[id]?.memory),states[id],seed,index));
  }
  if(!boards.aster){
    return {states:next,stats};
  }
  for(const density of [8,32]){
    const id='pillbug'+density;
    keep(id,land(states[id],seed,index,density));
  }
  for(const axis of ['plain','mirrored']){
    const id='kraken-'+axis;
    const [body,brain]=L.make({axis,belief:states[id]??null});
    const {eaten,grabs,dist}=L.K.day(body,brain,seed,{secs:18});
    keep(id,{state:brain.memory().belief,stats:{room:axis,eaten,grabs,dist}});
  }
  return {states:next,stats};
}
