// Matched physical prefixes, short visual coupling windows.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));

function withGain(grove,gain,simulate){
  const native=grove.sensitivity;
  try{
    grove.sensitivity=gain;
    return simulate();
  }finally{
    grove.sensitivity=native;
  }
}

export function run({id,sea,folder,trial,balance=false}){
  const host=read('kraken/results/omission-v1/start'+id+'.json');
  const previous=read(folder+'/brief'+id+'.json');
  const [{rows,pair}]=read(folder+'/wave.json');
  const {grove,pressureOrgan,...prior}=sea.plasticity;
  assert.deepEqual(prior,host.plasticity);
  assert.equal(grove.sensitivity,4);
  const forks=rows.filter(r=>r.state&&r.recipient===0);
  const data=[];
  const old=balance?read(folder+'/windows'+id+'.json'):null;
  for(const onset of [114,112,116]){
    let base;
    for(const {mode,answer,state} of forks){
      let pressures;
      const levels=balance?[0,null,.5,-.5,.95,-.95,.99999,-.99999]:[null];
      for(const level of levels)
      for(const ticks of balance?[level===0?[]:[3]]:[[],[1],[2],[3],[1,2],[1,3],[2,3]]){
        const gain=level?Math.atanh(level)/pressures[onset+base.at+3]:4;
        assert(Number.isFinite(gain));
        const school=structuredClone(host);
        school.energy=1;
        school.plasticity=sea.plasticity;
        school.lobes[0].grove={p:state.slice(),terminal:0};
        const physical=[],controls=[],pressure=[];
        const {frames,first,at}=withGain(grove,gain,()=>trial(null,onset-1,{school,pair,clearance:true,
          cut:{lock:true,blindGrove:true},angle:1.14,r:1.53,onsets:[],audit:true,
          film:true,window:110,observe:(body,t)=>{
            if(balance)assert.equal(body.brain.plasticity.grove.sensitivity,gain);
            physical.push([...body.d.qpos,...body.d.qvel]);
            controls.push([...body.d.ctrl]);
            pressure.push(body.brain.lobes[0].grove.terminal);
            if(base&&base.valid)body.brain.cut.blindGrove=!ticks.includes(t+1-base.at);
          }}));
        pressures??=pressure;
        assert.deepEqual(pressure,pressures);
        const hits=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1]));
        const tape=hits.join('');
        const valid=at>0&&first!==0&&at+25<=hits.length;
        const end=valid?onset+at+(balance?3:1):physical.length;
        const prefix=[physical.slice(0,end),controls.slice(0,end),hits.slice(0,end-onset)];
        base??={at,first,valid,prefix,controls,tape};
        assert.deepEqual([at,first,valid,prefix],[base.at,base.first,base.valid,base.prefix]);
        if(!ticks.length)assert.equal(tape,base.tape);
        if(onset===114&&['1','12'].includes(ticks.join(''))){
          const ref=previous.find(r=>r.mode===mode&&r.duration===ticks.length);
          assert.equal(tape,ref.tape);
        }
        const changed=controls.findIndex((v,i)=>v.some((u,j)=>u!==base.controls[i][j]));
        if(valid&&ticks.length)assert(changed<0||changed>=onset+at+ticks[0]);
        const side=first===1?2:1;
        const release=hits.findIndex((h,i)=>i>=at&&!(h&side));
        data.push({onset,mode,answer,ticks,at,first,valid,tape,
          hold:valid?(release<0?hits.length:release)-at:null,censored:valid&&release<0,
          occupancy:valid?hits.slice(at,at+25).filter(h=>h&side).length:null,
          lag:changed<0?null:changed-onset-at});
        if(balance){
          if(!level)assert.equal(tape,old.find(r=>r.mode===mode&&r.onset===onset&&
            String(r.ticks)===String(ticks)).tape);
          if(valid){
            const terminal=pressure[onset+at+3];
            const opening=ticks.length?Math.tanh(gain*terminal):0;
            if(level)assert(Math.abs(opening-level)<1e-14);
            const returns=hits.filter((h,i)=>i>at&&(h&side)&&!(hits[i-1]&side)).length;
            Object.assign(data.at(-1),{level,gain,terminal,opening,returns});
          }
        }
        if(!valid)break;
      }
    }
    console.log(id,onset,base.at,base.first,base.valid);
  }
  writeFileSync(folder+(balance?'/balance':'/windows')+id+'.json',JSON.stringify(data)+'\n');
}
