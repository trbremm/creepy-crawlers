import {landscape} from './dreamscape_school.mjs';
import {Anticipation} from '../volumes/quill_anticipation.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const {card,weights,mirror,practice,seed,mask,shift=0}=JSON.parse(readFileSync(0,'utf8'));
assert(shift===0 || (!practice && shift===12));
const skills=new Set(['seek','warm','trail','avoid','flee']);
const round=n=>Math.round(n*1e5)/1e5;
function trip(initial,ear,rise,cut={},restart=false){
  let q=new Anticipation(card,initial,cut);
  const surface=landscape(seed,mask,[.04*Math.sin(seed),.03*Math.cos(seed)]);
  const original=(mask&4?18:13)+seed%3;
  const delay=original+shift;
  let atOriginal;
  const wall=7+seed%3;
  let position=0,lateral=0,meal=null,departure=null,before=null,escape=null;
  const actions=[], prefix=[], release=[];
  for(let t=-22;t<(practice?delay+1:120);t++){
    if(t===original)atOriginal=round(position);
    if(t===delay)before=position;
    const x=Array(22).fill(0);
    if(t===0)x[16+ear]=1;
    const blocked=position>=wall && lateral<4;
    x[8]=blocked ? .98:0;
    x[11]=!cut.noScent && position>=3 && meal===null ? .31:0;
    if(cut.predator && t>=10)x[5]=.8;
    const hunger=t<delay ? .32:rise && meal===null ? .92:.04;
    const body={hunger,cold:.48};
    const action=q.step(x,body,skills,!!practice);
    if(t===-1)assert.equal(action,'warm');
    if(t<0)continue;
    if(t<delay)prefix.push(action);
    if(actions.at(-1)?.[1]!==action)actions.push([t,action]);
    release.push(round(q.release));
    const p=[.1+position/1000,.09+lateral/1000];
    const slope=(surface.height([p[0]+.001,p[1]])-surface.height(p))/.001;
    const speed=.75+.25*surface.friction(p)/.32-slope;
    if(action==='avoid')lateral+=speed;
    if(action==='flee')escape??=t;
    if(action==='seek'||action==='trail'){
      departure??=t;
      if(!blocked)position+=speed;
    }else if(action==='warm'||action==='flee')position=Math.max(0,position-speed);
    if(position>=20 && hunger>.8 && meal===null)meal=t;
    if(restart && t===4)
      q=new Anticipation(card,null,cut,JSON.parse(JSON.stringify(q.save())));
  }
  if(!practice)assert.deepEqual(q.weights,initial);
  return {ear,rise,delay,departure,before:round(before),pass:rise?before>=3:before<=1,
    meal,escape,actions,prefix,release,weights:q.weights,...(shift?{atOriginal}:{})};
}

if(practice){
  let memory=weights;
  const lessons=[];
  for(const ear of [seed%2,1-seed%2]){
    const r=trip(memory,ear,ear===mirror);
    memory=r.weights;
    lessons.push(r);
  }
  console.log(JSON.stringify({lessons,weights:memory}));
}else{
  const result={};
  for(const [name,cut] of Object.entries({live:{},reset:{reset:true},noScent:{noScent:true},mean:{mean:true},fixed:{fixed:true},
    off:{off:true},erase:{erase:true},predator:{predator:true},untrained:{}})){
    const w=name==='untrained'?[0,0]:weights;
    result[name]=[0,1].map(ear=>trip(w,ear,ear===mirror,cut));
  }
  for(const [i,r] of result.live.entries()){
    const reset=result.reset[i];
    assert.equal(reset.meal,r.meal);
    assert.deepEqual(reset.prefix,r.prefix);
    const surprise=trip(weights,r.ear,!r.rise);
    assert.deepEqual(surprise.prefix,r.prefix);
    assert.equal(surprise.before,r.before);
    assert.deepEqual(trip(weights,r.ear,r.rise,{},true),r);
  }
  console.log(JSON.stringify(result));
}
