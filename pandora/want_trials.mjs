import {readFileSync} from 'node:fs';
import {explorer} from './first_want.mjs';
import {actions,observation,select} from './light_mind.mjs';
import {room,simulate,random} from './light_world.mjs';

const cfg=JSON.parse(readFileSync(0,'utf8'));
const {plan,seed,baseline,table}=cfg;
const names=['east','north','wait'];
function experiment(id,control='progress',arm='live',resume=null){
  const pool=actions(table,arm).filter(a=>names.includes(a.name)&&(!a.slot||a.slot===30));
  const brain=explorer(cfg,resume??{},control);
  const history=[],journal=[];
  let checkpoint;
  for(let i=resume?48:0;i<96;i++){
    const target=(id+(i>=48?1:0))%3;
    const noise=(id+2)%3;
    const a=control==='previous'?select(pool,history,{
      first:plan.first,strategy:'repair',order:['effort','axes','bend','sequence','timing','interactions']
    },random(seed+i)):brain.choose(pool);
    const j=names.indexOf(a.name);
    // Evaluator moves the learnable opportunity. Only readings reach the learner.
    const env={...room(seed,id,baseline),directional:0,occlusion:0,tiltGain:0,
      angle:target===0?0:90,gradient:target===2?0:65,lag:0};
    const k=seed*10007+i*103+id*233;
    const rand=random(k+41);
    const lampTrace=Array.from({length:37},(_,t)=>t<4?0:
      j===noise?30*(rand()-.5):target===2&&j===target?9*Math.sin(t/9):0);
    const {frames}=simulate(a,env,k,{lampTrace});
    const o=observation(a,frames);
    history.push(o);
    const result=brain.observe(a,o.trace);
    journal.push({i,choice:a.name,units:a.units,kind:j===noise?'noise':j===target?'pattern':'quiet',
      travel:Math.hypot(...o.pose.slice(0,2))/6,trace:o.trace,...result});
    if(i===47)checkpoint=structuredClone(brain.memory);
  }
  if(resume)return journal;
  const counts=part=>Object.fromEntries(['pattern','noise','quiet'].map(k=>[k,part.filter(r=>r.kind===k).length]));
  const gap=Object.entries(brain.memory).filter(([,v])=>v.visits>=4&&v.error>4&&v.before-v.after<.03).map(([k])=>k);
  return {journal,checkpoint,memory:brain.memory,gap,early:counts(journal.slice(0,18)),
    changed:counts(journal.slice(48,72)),total:counts(journal)};
}
function roomTest(id){
  const main=experiment(id);
  const comparisons={};
  for(const control of ['cut','surprise','previous']){
    const {early,changed,total}=experiment(id,control);
    comparisons[control]={early,changed,total};
  }
  const cuts={};
  for(const arm of Object.keys(table)){
    const run=arm==='live'?main:experiment(id,'progress',arm);
    cuts[arm]=run.journal.reduce((s,x)=>s+x.travel,0);
  }
  return {...main,comparisons,cuts};
}
console.log(JSON.stringify([0,1,2].map(i=>cfg.resume?
  experiment(i,'progress','live',cfg.resume[i]):roomTest(i))));
