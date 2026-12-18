import {school,develop as chooser} from '../volumes/value.mjs';
import {readFileSync} from 'node:fs';
import {active} from '../volumes/reafference.mjs';
import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/inquiry.mjs';

const {board,seed,lags,worlds,window,noise,lessons,modes}=JSON.parse(readFileSync(0,'utf8'));
const {mesh,sites,gain,sync,inquiry:g}=board;
const zero=()=>Array(8).fill(0);
const cells=school(board.value,lessons);
const blank=school(board.value,[]);
function run(n,world,mode,start,offset=0,schedule=new Map()){
  const practice=world==='practice';
  const body=tissue({...mesh,ports:[]},start?.body);
  const brain=active(board,seed,start?.brain);
  const ear=develop(board,start?.ear);
  const s=structuredClone(start?.wire??{x:[],y:[],next:zero()});
  const physical=mode==='two'?{...board,value:{...board.value,budget:2}}:board;
  const organ=chooser(physical,mode==='cut'?blank:cells,start?.value);
  const local=structuredClone(start?.local??{waiting:[],lastAsk:-1000});
  const result={moves:[],probes:[],truth:[],answers:[],doubts:[],decisions:[],reports:[],choice:[],abstain:[]};
  for(let i=0;i<n;i++){
    const t=i+offset;
    const motor=brain.step(body.displacement(sites));
    const probe=mode==='shuffle'?zero():s.next;
    if(schedule.has(t)){
      probe[schedule.get(t)]=-g.reverse;
      organ.spend();
    }
    const band=board.value.body==='long'?
      Math.floor((t+seed%103)/(197+seed%61))%2:Math.floor((t+seed%71)/(121+seed%57))%2;
    const failing=t<window&&(world==='loss'||(world==='switch'&&band===0));
    const replace=t<window&&(['substitute','all'].includes(world)||
                                 (world==='switch'&&band===1));
    const command=motor.map((v,k)=>v+probe[k]);
    const impulses=[],external=[];
    if(world==='taps'&&t<window&&t%47===13)external.push([Math.floor(t/47)%8,1]);
    motor.forEach((v,k)=>{
      if(v){
        result.moves.push([t,k]);
        if(replace)result.truth.push([t,k]);
        impulses.push([k,v]);
      }
      if(probe[k]){
        result.probes.push([t,k]);
        impulses.push([k,probe[k]]);
      }
    });
    // Load intervention depends on physical impulse magnitude alone.
    // In 'all' even the smallest impulse is intercepted.
    const transmitted=impulses.filter(pair=>{
      if(!replace||(world!=='all'&&Math.abs(pair[1])<.5))return true;
      external.push(pair);
      return false;
    });
    function velocity(){
      if(!transmitted.length)return zero();
      const v=body.save().v;
      return mesh.inputs.map(j=>v[j]);
    }
    const before=velocity();
    for(const [k,v] of transmitted)body.excite(mesh.inputs[k],v);
    const delivery=velocity().map((v,k)=>(v-before[k])*gain);
    for(const [k,v] of external)body.excite(mesh.inputs[k],v);
    body.step({});
    const face=body.displacement(mesh.inputs);
    s.x.push(body.displacement(sites));
    s.y.push(face.map((v,k)=>failing?0:delivery[k]+sync.mount*v));
    const x=s.x.length>lags[0]?s.x.shift():Array(16).fill(0);
    const y=s.y.length>lags[1]?s.y.shift():zero();
    const heard=practice?y:y.map((v,k)=>v+noise[t][k]);
    const a=ear.step(x,heard,command,practice);
    organ.tick();
    s.next=zero();
    if(practice)continue;
    for(const [k,v,answer] of a.answers){
      if(organ.save().pending)organ.hear(answer);
      result.answers.push([t,k,v,answer]);
    }
    for(const k of a.doubts){
      local.waiting.push([t+g.deadline,k]);
      result.doubts.push([t,k]);
    }
    a.motorOut.forEach((v,k)=>{
      if(!v)return;
      const decision=organ.choose(),memory=organ.save();
      const available=memory.left&&!memory.pending;
      const ask=mode==='early'?available:mode==='spaced'?available&&t-local.lastAsk>=240:
        mode==='none'||mode==='shuffle'?false:decision.action==='ask';
      result.choice.push([t,k,decision.action,decision.loss[1],memory.left,!!ask]);
      if(ask){
        s.next[k]=v;
        organ.spend();
        local.lastAsk=t;
      }
    });
    while(local.waiting.length&&local.waiting[0][0]<=t){
      const [,k]=local.waiting.shift();
      const decision=organ.choose();
      const eligible=decision.drive[1]>decision.drive[2];
      const outcome=eligible&&(decision.answer||mode!=='censored')?decision.answer:null;
      result.decisions.push([t,k,outcome]);
      if(outcome===null)result.abstain.push([t,k]);
      else if(outcome)result.reports.push([t,k]);
    }
  }
  return {result,end:{body:body.save(),brain:brain.save(),ear:ear.save(),wire:s,local,value:organ.save()}};
}
const learned=run(3000,'practice','live').end;
const results={};
const duration=window+sync.depth+2*sync.transit+g.deadline;
for(const world of worlds){
  results[world]={};
  for(const mode of modes){
    const schedule=new Map();
    if(mode==='shuffle'){
      let z=seed;
      for(const [,k] of results[world].live.probes){
        let t;
        do{
          z=(Math.imul(z,1664525)+1013904223)>>>0;t=z%window;
        }while([...schedule.keys()].some(v=>Math.abs(v-t)<15));
        schedule.set(t,k);
      }
    }
    const start=mode==='two'?{...learned,value:undefined}:learned;
    const trial=run(duration,world,mode,start,0,schedule);
    results[world][mode]=trial.result;
    if(world==='switch'&&mode==='live'){
      const mid=trial.result.probes[0][0]+1;
      const a=run(mid,world,mode,learned);
      const b=run(duration-mid,world,mode,JSON.parse(JSON.stringify(a.end)),mid);
      if(JSON.stringify(b.end)!==JSON.stringify(trial.end))throw Error('restart state');
      for(const k of Object.keys(b.result))
        if(JSON.stringify(a.result[k].concat(b.result[k]))!==JSON.stringify(trial.result[k]))
          throw Error('restart '+k);
    }
  }
}
console.log(JSON.stringify({cells,results}));
