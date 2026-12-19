// Frozen pre-cue histories. No teacher signals in this physical replay.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));
export function run({id,sea,folder,trial,film}){
  const host=read('kraken/results/omission-v1/start'+id+'.json');
  const {grove,pressureOrgan,...prior}=sea.plasticity;
  assert.deepEqual(prior,host.plasticity);
  const [{rows,pair}]=read(folder+'/wave.json');
  const data=[];
  let common;
  for(const {recipient,mode,answer,state} of rows.filter(r=>r.state)){
    for(const blind of [false,true]){
      if(film&&(blind||recipient!==0))continue;
      const school=structuredClone(host);
      school.energy=1;
      school.plasticity=sea.plasticity;
      school.lobes[0].grove={p:state.slice(),terminal:0};
      assert.equal(state.length,grove.sheet.sites.length);
      let pressure;
      const {before,first,at,held,frames}=trial(null,123,{school,pair,clearance:true,
        cut:{lock:true,blindGrove:blind},angle:1.14,r:1.53,film,onsets:[],audit:true,window:110,
        observe:(body,t)=>{if(t===0)pressure=body.brain.lobes[0].grove.terminal;}});
      common??=before;
      assert.deepEqual(common,before);
      assert.equal(Math.sign(pressure),answer);
      if(film)writeFileSync(folder+'/'+mode+'.frames',JSON.stringify(frames));
      data.push({recipient,mode,blind,answer,pressure,first,at,held:Math.min(held,25)});
    }
  }
  if(!film)writeFileSync(folder+'/body'+id+'.json',JSON.stringify(data)+'\n');
}
