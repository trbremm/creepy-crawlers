import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {Terrain} from '../docs/bolt/recall/terrain.js';
import {SoundMap,ListeningTrip} from '../docs/bolt/recall/sound-map.js';
import {start,onIce} from '../docs/bolt/recall/course.js';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
import {scentEye} from '../docs/pillbug/lamina.mjs';
import router from './terrain-router.mjs';
import {trial} from './axis-fixtures.mjs';
const require=createRequire(import.meta.url);
const brain=require('../docs/memory/engine.js');
const parts=require('../docs/memory/parts.json');
const {PlaceRegister}=require('../docs/bolt/place-memory.js');
const ear=require('../docs/bolt/thumper.js');
const axis=makeAxis(records);

function survey(source){
  const map=new SoundMap(new Terrain(brain,parts,PlaceRegister,router),PlaceRegister);
  const trip=new ListeningTrip(map,ear,start);
  const signal=ear.wave(source,'flat');
  trip.tune(signal);
  const r=trial({seed:11,terrain:map.terrain,course:trip.course,observe(p,t){
    if(!t){p.listening=trip;p.vibration=signal;}
  }},axis);
  const back=new ListeningTrip(map,ear,start);
  assert(back.recalled);
  return {signal,goal:back.fit.goal,survey:r.supply};
}

function visit({signal,goal},seed,slick,end){
  const receiver=ear.receiver(),eye=scentEye(0);
  let progress=0,surge=0,pilot;
  function effort(watts){surge+=eye(watts/6.5)**2;}
  const result=trial({course:[goal],seed,observe(p,t){
    if(!t){pilot=p;if(slick)p.slickTicks=1101;}
    if(t)effort(p.energy.sample.driveWatts);
    assert(!onIce(p.ball.pos));
    const frame=receiver(signal(p.ball.pos,t*p.ports.dt),t);
    if(frame)progress=frame.cycles*ear.speed/ear.carrier;
  }},()=>Boolean(end));
  effort(pilot.energy.sample.driveWatts);
  return {supply:result.supply,progress,surge,arrived:result.targets,seconds:result.seconds,pos:pilot.ball.pos};
}

class Habit {
  constructor(mode,prior){
    this.mode=mode;this.prior=prior;this.pair=[];this.count=0;
  }
  choose(){
    if(!this.count||this.mode==='school')return this.prior;
    if(this.pending!==undefined)return this.pending;
    return Number(this.pair[1].cost<this.pair[0].cost);
  }
  learn(end,{supply,progress,surge,arrived}){
    this.retrieved=false;
    if(this.mode==='school'||(this.mode==='freeze'&&this.count>=8))return;
    const cost=supply/(this.mode==='noEar'?1:Math.max(.03,progress))+(arrived?0:100);
    const old=this.pair[end];
    const regret=old?cost/old.cost-1:0;
    const surprise=old?Math.abs(surge/old.surge-1):0;
    const retrieve=['recall','noEye','noEar'].includes(this.mode);
    const useEye=this.mode!=='cost'&&this.mode!=='noEye';
    const changed=this.mode==='original' ? Math.max(Math.abs(regret),surprise)>.30 :
      (this.mode==='cost'||this.mode==='both'||retrieve) && (regret>.15 ||
      (useEye&&regret>.06&&surprise>.08));
    const familiar=this.first?.[end];
    if(retrieve&&changed&&this.pending===undefined&&familiar&&
       Math.abs(cost/familiar.cost-1)<.08&&(!useEye||Math.abs(surge/familiar.surge-1)<.08)){
      this.pair=this.first.slice();
      this.retrieved=true;
      this.count++;
      return false;
    }
    const alarm=changed&&this.pending===undefined;
    this.count++;
    const probe=!old || alarm || (this.mode==='routine'&&this.count%8===0);
    this.pair[end]=!old||probe||this.pending!==undefined?{cost,surge}:
      {cost:.6*old.cost+.4*cost,surge:.6*old.surge+.4*surge};
    this.pending=probe&&this.pending===undefined?1-end:undefined;
    if(this.count===2)this.first=this.pair.slice();
    return Boolean(alarm);
  }
}

function run(source,seed,swap,scan=survey(source),from=8,until=16){
  const prior=Number(axis({pos:start,velocity:[0,0],th:-Math.PI/2},scan.goal));
  const history=new Map();
  const modes=['school','freeze','settle','routine','original','cost','both','noEye','noEar','recall'];
  const rows=modes.map(mode=>{
    const habit=new Habit(mode,prior);
    const visits=[];
    for(let i=0;i<24;i++){
      const end=habit.choose();
      const key=2*i+end;
      if(!history.has(key))history.set(key,visit(scan,seed+i,swap&&i>=from&&i<until,end));
      const r=history.get(key);
      const {supply,progress,surge,arrived}=r;
      const alarm=Boolean(habit.learn(end,{supply,progress,surge,arrived}));
      visits.push({...r,end,alarm,retrieved:habit.retrieved,miss:Math.hypot(...source.map((v,k)=>v-r.pos[k]))});
    }
    return {mode,visits};
  });
  return {source,seed,swap,from,until,goal:scan.goal,survey:scan.survey,rows};
}
const shifted=process.argv.includes('--shifted');
const fresh=process.argv.includes('--fresh')||shifted;
const targets=shifted?[[.78,1.17],[.24,1.17],[.68,1.01],[.32,1.34],[.54,.92],[.54,1.43]]:
  fresh?[[.76,1.18],[.26,1.18],[.66,1.03],[.34,1.32],[.56,.94],[.56,1.41]]:
  [[.73,1.18],[.5,.95],[.34,1.02]];
if(fresh){
  for(const p of targets){
    const scan=survey(p);
    for(const seed of (shifted?[701,801,901]:[401,501,601]))for(const swap of [false,true]){
      const r=run(p,seed,swap,scan,...(shifted?[10,18]:[]));
      console.log(JSON.stringify(r));
    }
  }
}else for(const p of targets){
  const r=run(p,301,true);
  console.log(p,r.goal,r.survey);
  for(const {mode,visits} of r.rows){
    console.log(mode,visits.map(v=>v.end).join(''),visits.filter(v=>v.alarm).length,
      visits.filter(v=>v.arrived&&v.miss<.15).length,visits.reduce((s,v)=>s+v.supply,0).toFixed(2));
  }
}
if(process.argv.includes('--inspect'))for(const p of [[.73,1.18],[.5,.95],[.34,1.02]]){
  const scan=survey(p);
  for(const end of [0,1])for(const slick of [false,true]){
    const vs=Array.from({length:5},(_,i)=>visit(scan,301+i,slick,end));
    console.log(p,end,slick,...['supply','progress','surge','seconds'].map(k=>vs.map(v=>v[k].toFixed(3)).join('/')));
  }
}
