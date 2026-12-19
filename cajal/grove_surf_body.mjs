// Matched pressure stimulation. No forecast or actuator replacement.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {charge} from '../docs/kraken/touch_trace.mjs';
const read=p=>JSON.parse(readFileSync(p));

export function run({id,sea,folder,trial}){
  const onset=[112,114,116][id];
  const host=read('kraken/results/omission-v1/start1.json');
  const {surf, touchTrace:g}=sea.plasticity;
  const rows=[];
  let prefix;
  for(const mode of ['intact','cut','mute'])for(const world of [1,-1])for(const direction of [1,-1]){
    const school=structuredClone(host);
    school.plasticity=sea.plasticity;
    school.energy=1;
    school.lobes[5].surf=read(folder+'/source'+world+'.json');
    let cue,pose;
    const work=[];
    const {at,first,frames}=trial(null,onset-1,{school,clearance:true,
      cut:{lock:true,blindGrove:true,isolateSurf:mode==='cut',muteSurf:mode==='mute'},
      angle:1.14,r:1.53,onsets:[],audit:true,film:true,window:110,observe(body,t){
        const l=body.brain.lobes[1];
        if(t===-1){
          const pre=[...body.d.qpos,...body.d.qvel,...body.d.ctrl];
          prefix??=pre;
          assert.deepEqual(pre,prefix);
          for(const j of [5,6]){
            assert.deepEqual(l.skin[j],[0,0]);
            const time=direction===1?j-1:10-j;
            for(let k=0;k<10;k++)l.skin[j]=charge(g,l.skin[j],Number(k===time),k);
          }
        }
        if(t>=0)work.push(body.effort);
        if(t===0){
          assert.deepEqual(body.last.touch[1],[0,0,0,0,0,1,1,0]);
          const predicted=surf.bank.map(b=>l.surf[b.output]);
          cue={predicted,torque:[...body.d.ctrl].slice(16,24),q:[...body.d.qpos]};
        }
        if(t===1)pose=[...body.d.qpos];
      }});
    const tape=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1])).join('');
    rows.push({onset,mode,world,direction,at,first,tape,work,...cue,pose});
  }
  for(const mode of ['mute','cut']){
    const q=rows.filter(r=>r.mode===mode);
    for(const r of q)assert.deepEqual([r.q,r.pose,r.tape,r.torque],[q[0].q,q[0].pose,q[0].tape,q[0].torque]);
  }
  writeFileSync(folder+'/body'+id+'.json',JSON.stringify(rows)+'\n');
}
