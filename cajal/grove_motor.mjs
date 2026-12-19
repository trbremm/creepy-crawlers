// Offline intervention at the boundary between the mantle and simulator.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));

export function run({id,sea,folder,trial}){
  assert.equal(id,1);
  const host=read('kraken/results/omission-v1/start1.json');
  const [{rows,pair}]=read(folder+'/wave.json');
  const {state}=rows.find(r=>r.state&&r.recipient===0&&r.answer===1);
  const archive=read(folder+'/balance1.json');
  const output=[];
  for(const onset of [112,114,116]){
    const refs=[0,null].map(level=>archive.find(r=>r.onset===onset&&r.answer===1&&r.level===level));
    const {at,first}=refs[0];
    assert.equal(first,-1);
    const donors=[];
    let prefix;
    for(const arm of [null,'all',0,1,2,3,4,5,6,7,'tip','others']){
      for(const exposed of [0,1]){
        const school=structuredClone(host);
        school.energy=1;
        school.plasticity=sea.plasticity;
        school.lobes[0].grove={p:state.slice(),terminal:0};
        const before=[],touch=[];
        let request,applied,original;
        function observe(body,t){
          if(t<at+3)before.push([...body.d.qpos,...body.d.qvel,...body.d.ctrl]);
          body.brain.cut.blindGrove=!(exposed&&t===at+2);
          if(t===at+2){
            for(let n=0;n<body.d.ncon;n++){
              const c=body.d.contact.get(n);
              const g=[...c.geom];
              c.delete?.();
              if(!g.includes(65))continue;
              const b=body.m.geom_bodyid[g.find(x=>x!==65)];
              body.ids.forEach((v,i)=>{if(v.includes(b))touch.push([i,v.indexOf(b)]);});
            }
            assert(touch.length);
            original=body.brain.step;
            body.brain.step=function(s){
              this.step=original;
              request=structuredClone(original.call(this,s));
              applied=structuredClone(request);
              if(arm===null)donors.push(request);
              else{
                assert.deepEqual(request,donors[exposed]);
                for(const key of ['torque','suck'])for(let i=0;i<8;i++){
                  for(let j=0;j<8;j++){
                    const tip=key==='suck'&&i===1&&j===7;
                    if(arm==='all'||i===arm||(arm==='tip'&&tip)||(arm==='others'&&!tip))
                      applied[key][i][j]=donors[1-exposed][key][i][j];
                  }
                }
              }
              return applied;
            };
          }
        }
        const {frames,at:start}=trial(null,onset-1,{school,pair,clearance:true,
          cut:{lock:true,blindGrove:true},angle:1.14,r:1.53,onsets:[],audit:true,
          film:true,window:110,observe});
        assert.equal(sea.brain.step,original);
        assert.equal(at,start);
        prefix??=before;
        assert.deepEqual(before,prefix);
        const tape=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1])).join('');
        if(arm===null)assert.equal(tape,refs[exposed].tape);
        if(arm==='all')assert.equal(tape[at+3],refs[1-exposed].tape[at+3]);
        const hits=[...tape.slice(at)].map(h=>Number(h)&1);
        output.push({onset,arm,exposed,touch,at,tape,hold:hits.includes(0)?hits.indexOf(0):hits.length,
          occupancy:hits.slice(0,25).reduce((a,b)=>a+b),request:arm===null?request:undefined});
      }
    }
  }
  writeFileSync(folder+'/motor1.json',JSON.stringify(output)+'\n');
}
