// Offline receptor intervention, with the original v15 tissue restored on exit.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));

export function run({id,sea,folder,trial}){
  const host=read('kraken/results/omission-v1/start'+id+'.json');
  const baseline=read(folder+'/body'+id+'.json');
  const [{rows,pair}]=read(folder+'/wave.json');
  const {grove,pressureOrgan,...prior}=sea.plasticity;
  assert.deepEqual(prior,host.plasticity);
  const native=grove.sensitivity;
  assert.equal(native,4);
  const forks=rows.filter(r=>r.state&&r.recipient===0);
  assert.deepEqual(forks.map(r=>r.answer),[1,-1]);
  const data=[],extended=[];
  try{
    for(const onset of [124,114,134]){
      let common;
      const terminals=new Map();
      for(const gain of [0,4,8,16,-16]){
        grove.sensitivity=gain;
        const outcomes=[];
        for(const {mode,answer,state} of forks){
          const school=structuredClone(host);
          school.energy=1;
          school.plasticity=sea.plasticity;
          school.lobes[0].grove={p:state.slice(),terminal:0};
          let pressure;
          const film=onset===114&&gain!==16;
          const {before,first,at,held,frames}=trial(null,onset-1,{school,pair,clearance:true,film,
            cut:{lock:true,blindGrove:false},angle:1.14,r:1.53,onsets:[],audit:true,window:110,
            observe:(body,t)=>{
              if(t===0){
                assert.equal(body.brain.plasticity.grove.sensitivity,gain);
                pressure=body.brain.lobes[0].grove.terminal;
              }
            }});
          common??=before;
          assert.deepEqual(before,common);
          if(!terminals.has(mode))terminals.set(mode,pressure);
          assert.equal(pressure,terminals.get(mode));
          assert.equal(Math.sign(pressure),answer);
          let limited=held;
          if(film){
            const hits=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1]));
            assert.equal(hits.length,110);
            let streak=0;
            limited=0;
            for(const h of hits.slice(0,at+25)){
              streak=h&(first===1?2:1)?streak+1:0;
              limited=Math.max(limited,streak);
            }
            const target=Math.sign(gain)*answer;
            const start=target?hits.join('').indexOf((target===1?'2':'1').repeat(25)):-1;
            extended.push({gain,mode,target,start,hits:hits.join('')});
          }
          const contact={first,at,held:Math.min(25,limited)};
          if(onset===124&&(gain===0||gain===native)){
            const ref=baseline.find(r=>!r.recipient&&r.mode===mode&&r.blind===(gain===0));
            assert.deepEqual({...contact,pressure},
              {first:ref.first,at:ref.at,held:ref.held,pressure:ref.pressure});
          }
          outcomes.push({mode,pressure,opening:Math.tanh(gain*pressure),...contact});
        }
        const reversal=gain!==0&&outcomes.every((r,i)=>
          r.first===Math.sign(gain)*forks[i].answer&&r.at>0&&r.held===25);
        if(!gain)for(const k of ['first','at','held'])assert.equal(outcomes[0][k],outcomes[1][k]);
        data.push({id,onset,gain,outcomes,reversal});
        console.log(id,onset,gain,reversal,outcomes.map(r=>[r.first,r.at,r.held]));
      }
    }
  }finally{grove.sensitivity=native;}
  writeFileSync(folder+'/extended'+id+'.json',JSON.stringify(extended)+'\n');
  writeFileSync(folder+'/gain'+id+'.json',JSON.stringify(data)+'\n');
}
