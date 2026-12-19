// Independent recording only. The transducer has no access to the schedules.
import {spawnSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import mendel from '../mendel/kraken_routes.cjs';
import {charge,read} from '../docs/kraken/touch_trace.mjs';
const load=name=>JSON.parse(readFileSync('kraken/results/wave-v1/'+name+'.json'));

// Cajal can read the pressure before the binary touch port discards amplitude.
function intensity(g,p,raw){
  return p[1]+raw*(1-Math.tanh(g.inhibition*p[0]));
}
const decode=x=>x>=1.25?2:x>=.5?1:0;

function patterns(g){
  const groups=Array.from({length:6},()=>({n:0,min:Infinity,max:-Infinity}));
  for(let mask=0;mask<2048;mask++){
    const u=Array.from({length:11},(_,i)=>(mask>>i)&1);
    const count=u.slice(1).filter((x,i)=>x&&!u[i]).length;
    let p=[0,0];
    for(let j=0;j<10;j++)p=charge(g,p,u[j],j);
    const x=intensity(g,p,u[10]);
    const group=groups[count];
    group.n++;
    group.min=Math.min(group.min,x);
    group.max=Math.max(group.max,x);
    assert.equal(decode(x),Math.min(2,count));
  }
  return groups;
}

function sweep(g){
  function sense(intervals,mode){
    let p=[0,0],out='';
    for(let i=0;i<=60;i++){
      const raw=Number(intervals.some(([start,end])=>start<=i&&i<end));
      if(i%10===0){
        out+=mode==='cut'?raw:read(g,p,raw);
        p[1]=0;
      }
      p=charge(g,p,raw,i%10,mode==='open');
    }
    return out;
  }
  const scores={};
  for(const mode of ['cut','open','intact']){
    const row={missed:0,extra:0,exact:0,merged:0,separate:0};
    for(let start=0;start<10;start++)for(let n=1;n<=30;n++){
      const span=[[start,start+n]];
      let ideal=sense(span,'cut');
      if(!ideal.includes('1'))ideal='0100000';
      const got=sense(span,mode);
      if(got===ideal)row.exact++;
      else if(!got.includes('1'))row.missed++;
      else row.extra++;
    }
    assert.equal(sense([],mode),'0000000');
    for(let a=1;a<10;a++)for(let b=a+2;b<=20;b++){
      const got=sense([[a,a+1],[b,b+1]],mode);
      if(got.match(/10+1/))row.separate++;
      else row.merged++;
    }
    row.extended={lost:0,adjacent:0,separate:0};
    for(let a=1;a<10;a++)for(let b=a+2;b<=40;b++){
      const got=sense([[a,a+1],[b,b+1]],mode);
      const n=got.split('1').length-1;
      row.extended[n<2?'lost':got.includes('11')?'adjacent':'separate']++;
    }
    scores[mode]=row;
  }
  assert.equal(scores.intact.exact,300);
  return scores;
}

export function run({id,sea,folder,trial,genome}){
  const host=load('wave')[0];
  const start=JSON.parse(readFileSync('kraken/results/omission-v1/start1.json'));
  const {state}=host.rows.find(r=>r.state&&r.recipient===0&&r.answer===1);
  const fixed=load('motor1').find(r=>r.onset===112&&r.arm===null&&!r.exposed).request;
  fixed.suck[1][7]=0;
  const native=sea.plasticity,old=mendel.read({...genome,version:15}).plasticity;
  const {touchTrace,...rest}=native;
  assert.deepEqual(rest,old);
  const rows=[];
  const shifts=[[-.0001,-.00015,-.00005],[0,-.00002,.00002],[.0001,.00005,.00015]][id];
  for(const shift of shifts){
    let reference;
    for(const mode of ['old','cut','intact','open','swap','restart']){
      sea.plasticity=mode==='old'?old:native;
      const school=structuredClone(start);
      school.energy=1;
      school.plasticity=sea.plasticity;
      school.lobes[0].grove={p:state.slice(),terminal:0};
      const cut={lock:true,blindGrove:true,blindSkin:mode==='cut',
        openSkin:mode==='open',swapSkin:mode==='swap'};
      let fresh;
      const tip=[],inside=[],pending=[],commands=[],solves=[];
      const mj=sea.mj;
      sea.mj=Object.create(mj);
      Object.defineProperty(sea.mj,'mj_step',{value:(m,d)=>{
        mj.mj_step(m,d);
        let hit=false;
        for(let n=0;n<d.ncon;n++){
          const c=d.contact.get(n),geoms=[...c.geom];
          if(geoms.includes(65)&&geoms.includes(16))hit=true;
          c.delete?.();
        }
        solves.push(Number(hit));
      }});
      function observe(body,t){
        if(t===4){
          const step=body.brain.step;
          body.brain.step=function(s){
            this.step=step;
            step.call(this,s);
            return structuredClone(fixed);
          };
        }
        if(t<0)return;
        tip.push(body.last.touch[1][7]);
        inside.push(body.last.touch[1][6]);
        pending.push(body.brain.lobes[1].skin?.[7][1]??0);
        if(t>=6&&t<16)commands.push([...body.d.ctrl]);
        if(t===5&&mode==='restart'){
          const snap=JSON.parse(JSON.stringify(body.save()));
          const child=spawnSync(process.execPath,['kraken/routes.mjs',folder,'skinRestart',String(id)],
            {input:JSON.stringify(snap),encoding:'utf8'});
          assert.equal(child.status,0,child.stderr);
          fresh=JSON.parse(child.stdout);
          body.restore(snap);
          Object.assign(body.brain.cut,cut);
        }
      }
      const {frames}=trial(null,111,{school,pair:host.pair,clearance:true,
        cut,angle:1.14+shift,r:1.53,onsets:[],audit:true,film:true,window:110,observe});
      sea.mj=mj;
      const tape=frames.slice(112).map(f=>Number(f.hits[0])+2*Number(f.hits[1])).join('');
      reference??={commands,tape};
      const delta=commands.map((v,i)=>v.map((x,j)=>x-reference.commands[i][j]));
      const largest=Math.max(...delta.flat().map(Math.abs));
      const row={shift,mode,tip:tip.join(''),inside:inside.join(''),pending:pending.slice(4,8),
        solves:solves.slice(1120).join(''),tape,largest,torque:delta[0][23]};
      if(mode==='cut')assert.deepEqual([largest,tape],[0,reference.tape]);
      if(fresh)assert.deepEqual(fresh,{commands,tip:tip.slice(6,16)});
      if(mode==='restart')assert.deepEqual({...row,mode:'intact'},rows.find(r=>r.shift===shift&&r.mode==='intact'));
      if(shift===shifts[0]&&mode==='old'){
        const source=load('clock1').find(r=>r.tick===5&&r.shift===shift);
        assert.deepEqual([row.tip,row.solves,tape],[source.sensory,source.tipSolves,source.tape]);
      }
      if(shift===shifts[0]&&['intact','swap'].includes(mode)){
        const ref=load('bit1').find(r=>r.shift===shift&&r.mode===(mode==='swap'?'inward':'tip'));
        rowMatches(ref,delta);
      }
      rows.push(row);
      console.log(shift,mode,row.tip.slice(4,9),largest);
    }
  }
  sea.plasticity=native;
  const swims=freePanel({sea,trial,state,host,old,native,id});
  writeFileSync(folder+'/skin'+id+'.json',JSON.stringify({scores:sweep(touchTrace),rows,swims,patterns:patterns(touchTrace),freshRestarts:shifts.length})+'\n');
}

function rowMatches(ref,delta){
  assert.equal(JSON.stringify(delta),JSON.stringify(ref.delta),'archived command replay');
}

// Independent scoring by contiguous solver contacts on each segment.
function freePanel({sea,trial,state,host,old,native,id}){
  const swims=[];
  for(const angle of [1.08,1.14,1.20]){
    let baseline;
    for(const mode of ['old','intact']){
      const school=JSON.parse(readFileSync('kraken/results/omission-v1/start'+id+'.json'));
      sea.plasticity=mode==='old'?old:native;
      school.energy=1;
      school.plasticity=sea.plasticity;
      school.lobes[0].grove={p:state.slice(),terminal:0};
      const lines=Array.from({length:64},()=>[]),inputs=[],commands=[];
      const reservoirs=[];
      const mj=sea.mj;
      sea.mj=Object.create(mj);
      Object.defineProperty(sea.mj,'mj_step',{value:(m,d)=>{
        mj.mj_step(m,d);
        const hit=new Uint8Array(64);
        for(let n=0;n<d.ncon;n++){
          const c=d.contact.get(n);
          for(const geom of c.geom)if(geom>0&&geom<=64)hit[geom-1]=1;
          c.delete?.();
        }
        hit.forEach((v,i)=>lines[i].push(v));
      }});
      trial(null,113,{school,pair:host.pair,clearance:true,cut:{lock:true},
        angle,r:1.53,onsets:[],audit:true,film:true,window:110,observe:body=>{
          commands.push([...body.d.ctrl]);
          inputs.push(body.last.touch.flat());
          if(mode==='intact')reservoirs.push(body.brain.lobes.flatMap(l=>l.skin.map(p=>p.slice())));
        }});
      sea.mj=mj;
      const events=[],added=[],multiple=[];
      let collision=0;
      for(const [segment,line] of lines.entries()){
        const observed=inputs.map(v=>v[segment]);
        const direct=observed.map((_,t)=>line[10*t]);
        const ideal=direct.slice();
        if(mode==='intact')for(let t=1;t<direct.length;t++){
          const p=reservoirs[t-1][segment];
          const x=intensity(native.touchTrace,p,direct[t]);
          let count=0;
          for(let j=t*10-9;j<=t*10;j++)if(line[j]&&!line[j-1])count++;
          assert.equal(decode(x),Math.min(count,2));
          if(count>=2)multiple.push({t,segment,p,raw:direct[t],x,count});
        }
        for(const m of line.join('').matchAll(/1+/g)){
          const sample=Math.ceil(m.index/10);
          const missed=10*sample>=m.index+m[0].length;
          const eligible=sample<ideal.length;
          events.push({segment,start:m.index,length:m[0].length,missed,eligible});
          if(eligible&&missed){
            if(ideal[sample])collision++;
            ideal[sample]=1;
          }
        }
        assert.deepEqual(observed,mode==='old'?direct:ideal);
        observed.forEach((v,t)=>{if(v&&!direct[t])added.push([t,segment]);});
      }
      baseline??=commands;
      const first=commands.findIndex((v,i)=>v.some((u,j)=>u!==baseline[i][j]));
      added.sort((a,b)=>a[0]-b[0]);
      if(first!==-1)assert(added.length&&first>=added[0][0]);
      swims.push({angle,mode,events,collision,added,first,multiple});
    }
  }
  sea.plasticity=native;
  return swims;
}
