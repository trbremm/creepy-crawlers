import {artist,school} from '../volumes/ink_eye.mjs';
import {mark,camera} from './sketch.mjs';
import {detail} from './outline.mjs';
import {develop} from '../volumes/escher.mjs';

function patch(p,m){
  return Array.from({length:5},(_,j)=>p[m.i+j*(m.dx+24*m.dy)]);
}

function lesson(a,deck){
  for(const [landed,fault,fee] of deck){
    const m={i:0,dx:1,dy:0,pressure:.8},p=Array(5).fill(0);
    if(landed)mark(p,5,m);
    const contact=landed^(fault===1),glimpse=landed^(fault===2);
    let act=a.open(contact,glimpse,fee,true);
    if(act===0)act=a.see(patch(p,m),fee,true);
    a.finish(act===6?.35:Number(act===4+landed)-(act===4?.12:0),true);
  }
  return a.save();
}

export function run({board,hand,saved,goal,deck,eyes,scene,examples,focus}){
  if(examples)return school(board.fovea,examples);
  const a=artist(board,hand,saved,focus);
  if(deck)return lesson(a,deck);
  const {budget,mode,dry,alarm,fault,price}=scene;
  const paper=Array(432).fill(0),events=[];
  let left=budget;
  function spend(kind,m,cost=1){
    if(cost>left)throw Error("overdraw");
    left-=cost;
    events.push({kind,m,left});
    return events.at(-1);
  }
  for(let n=1;left>0;n++){
    const m=a.stroke(goal);
    if(!m)break;
    const landed=Number(n!==dry);
    const before=patch(paper,m);
    if(landed)mark(paper,24,m);
    const e=spend(landed?"ink":"dry",m);
    const damage=n===dry||n===alarm?fault:0;
    e.contact=landed^(damage===1||damage===3);
    const delta=patch(paper,m).map((v,j)=>v-before[j]);
    e.glimpse=Number(Math.max(...delta)>.2)^(damage===2||damage===3);
    const fee=.2*price;
    let act=a.open(e.contact,e.glimpse,fee,false,left<price?"never":mode);
    if(act===0){
      const view=spend("look",m,price);
      view.patch=patch(paper,m);
      if(mode==="sham")view.patch=view.patch.map(x=>.8-Math.min(.8,x));
      act=a.see(view.patch,fee,false,mode);
    }
    a.finish(0,false);
    e.action=act;
    if(act===6)break;
    if(act===4&&left){
      spend("retry",m);
      mark(paper,24,m);
    }
  }
  const vote=(states,p)=>states.map(({organ,state})=>develop(organ,state).look(p).action);
  return {scene,events,paper,left,rock:vote(eyes.broad,camera(paper)),
          intact:vote(eyes.local,detail(paper,"piece"))};
}
