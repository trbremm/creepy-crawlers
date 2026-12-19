// Receptor-only intervention after the last physics step of first contact.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));

export function run({id,sea,folder,trial}){
  const host=read('kraken/results/omission-v1/start'+id+'.json');
  const previous=read(folder+'/extended'+id+'.json');
  const [{rows,pair}]=read(folder+'/wave.json');
  const {grove,pressureOrgan,...prior}=sea.plasticity;
  assert.deepEqual(prior,host.plasticity);
  assert.equal(grove.sensitivity,4);
  const forks=rows.filter(r=>r.state&&r.recipient===0);
  const onset=114;
  const data=[],brief=[];
  for(const approach of [false,true]){
    let blindPrefix;
    for(const {mode,answer,state} of forks){
      const ref=previous.find(r=>r.mode===mode&&r.gain===(approach?4:0));
      const touch=ref.hits.search(/[123]/);
      assert(touch>0);
      let baseline;
      for(const duration of (approach?[110,0]:[0,110,1,2,4,8])){
        const after=duration>0;
        const school=structuredClone(host);
        school.energy=1;
        school.plasticity=sea.plasticity;
        school.lobes[0].grove={p:state.slice(),terminal:0};
        const physical=[],controls=[],pressure=[];
        const {frames,first,at}=trial(null,onset-1,{school,pair,clearance:true,
          cut:{lock:true,blindGrove:!approach},angle:1.14,r:1.53,onsets:[],audit:true,
          film:true,window:110,observe:(body,t)=>{
            physical.push([...body.d.qpos,...body.d.qvel]);
            controls.push([...body.d.ctrl]);
            pressure.push(body.brain.lobes[0].grove.terminal);
            if(t===touch)body.brain.cut.blindGrove=!after;
            if(after&&t===touch+duration)body.brain.cut.blindGrove=true;
          }});
        assert.equal(at,touch);
        assert(first!==0);
        const hits=frames.slice(onset).map(f=>Number(f.hits[0])+2*Number(f.hits[1]));
        const tape=hits.join('');
        const end=onset+touch+1;
        const prefix=[physical.slice(0,end),controls.slice(0,end),tape.slice(0,touch+1)];
        if(!approach){
          blindPrefix??=prefix;
          assert.deepEqual(prefix,blindPrefix);
        }
        if(approach===after){
          assert.equal(tape,ref.hits);
          baseline={prefix,controls,pressure};
        }
        assert.deepEqual(prefix,baseline.prefix);
        assert.deepEqual(pressure,baseline.pressure);
        const changed=controls.findIndex((v,i)=>v.some((u,j)=>u!==baseline.controls[i][j]));
        const side=first===1?2:1;
        const release=hits.findIndex((h,i)=>i>=at&&!(h&side));
        const row={approach,after,mode,answer,at,first,terminal:pressure[end-1],
          hold:(release<0?hits.length:release)-at,censored:release<0,
          controlLag:changed<0?null:changed-onset-at,tape};
        if(duration===110||duration===0)data.push(row);
        else brief.push({...row,duration});
        if(id===1&&!approach&&duration===110){
          writeFileSync(folder+'/contact-'+mode+'.frames',JSON.stringify(frames));
        }
      }
    }
  }
  writeFileSync(folder+'/brief'+id+'.json',JSON.stringify(brief)+'\n');
  writeFileSync(folder+'/contact'+id+'.json',JSON.stringify(data)+'\n');
}
