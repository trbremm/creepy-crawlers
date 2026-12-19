// Offline pressure stimulation at the per-segment ports, no motor clamping.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {charge,readSkin} from '../docs/kraken/touch_trace.mjs';
const range=n=>Array.from({length:n},(_,i)=>i);
const read=p=>JSON.parse(readFileSync(p));
const zero=()=>range(8).map(()=>range(8).fill(0));
const training=[[0],range(7),[0,3,6],[0,2,6],[0,4,6]];
const exam=[[0],range(5),[0,2,4],[0,4,8],[0,2,5],[0,3,7]];
const offsets=[-2,-1,1,2];
export function run({sea,folder,job,id}){
  const {touchTrace:g,surf:sheet}=sea.plasticity;
  function apply(lobe,pos,form,phase){
    const skin=lobe.skin??=range(8).map(()=>g.sites.map(()=>0));
    for(let k=0;k<10;k++)for(let i=0;i<8;i++){
      skin[i]=charge(g,skin[i],Number(pos===i&&form.includes(k-phase)),k);
    }
  }
  if(job==='surfaceSchool'){
    for(const rounds of [4,128])for(const world of [1,-1]){
      const lobe={};
      function tick(pos,form,phase){
        apply(lobe,pos,form,phase);
        readSkin({lobes:[lobe],plasticity:sea.plasticity,cut:{isolateSurf:true}},g,zero());
      }
      for(let n=0;n<rounds;n++)for(const turn of range(4)){
        const k=(n+turn)%4;
        tick(3,training[k===3&&n%4>=2?4:k],n%2?1:3);
        tick(3+world*offsets[k],[0],5);
        tick(3,[],0);tick(3,[],0);
      }
      writeFileSync(folder+'/school'+rounds+'_'+world+'.json',JSON.stringify(lobe.surf)+'\n');
    }
    return;
  }
  const rows=[];
  const match=job==='surfaceMatch';
  const archive=match?read(folder+'/practice'+id+'.json'):null;
  const prefix={};
  for(const rounds of [4,128])for(const world of [1,-1])for(const isolateSurf of match?[false]:[false,true]){
    const school=read('kraken/results/omission-v1/start'+id+'.json');
    school.plasticity=sea.plasticity;
    school.lobes[0].surf=read(folder+'/school'+rounds+'_'+world+'.json');
    school.energy=1;
    sea.restore(school);
    const cut={isolateSurf,lock:true,blindGrove:true};
    Object.assign(sea.brain.cut,cut);
    for(let i=0;i<127;i++)sea.step();
    for(const t of [127,128,129]){
      const checkpoint=sea.save();
      prefix[t]??=[checkpoint.q,checkpoint.v];
      assert.deepEqual([checkpoint.q,checkpoint.v],prefix[t]);
      for(const [k,form] of exam.entries()){
        const y=4+world*offsets[k<2?k:1+Math.floor(k/2)];
        let base;
        for(const muteSurf of [true,false]){
          sea.restore(checkpoint);
          Object.assign(sea.brain.cut,cut,{muteSurf});
          const lobe=sea.brain.lobes[4];
          assert(lobe.skin.flat().every(v=>v===0));
          let norm;
          if(match){
            const ref=n=>archive.find(r=>!r.isolateSurf&&r.rounds===n&&r.world===world&&r.t===t&&r.k===k);
            norm=Math.hypot(...ref(rounds===4?128:4).out);
            const factor=norm/Math.hypot(...ref(rounds).out);
            for(const b of sheet.bank)for(const at of b.slow){
              lobe.surf[at]*=factor;
              assert(Math.abs(lobe.surf[at])<=2);
            }
          }
          apply(lobe,4,form,1);
          sea.step();
          assert.deepEqual(sea.last.touch[4],[0,0,0,0,1,0,0,0]);
          const torque=[...sea.d.ctrl].slice(64,72);
          if(muteSurf){base={torque,work:sea.effort,pose:[...sea.d.qpos]};continue;}
          const delta=torque.map((x,j)=>x-base.torque[j]);
          const out=sheet.bank.map(b=>lobe.surf[b.output]);
          if(match)assert(Math.abs(Math.hypot(...out)-norm)<1e-12);
          const motion=Math.max(...base.pose.map((x,j)=>Math.abs(x-sea.d.qpos[j])));
          if(isolateSurf)assert.equal(motion,0);
          const win=v=>v.every((x,j)=>y===j||v[y]>x+1e-10);
          rows.push({id,t,rounds,work:sea.effort,baseWork:base.work,world,isolateSurf,k,y,out,delta,motion,forecast:win(out),motor:win(delta.map(Math.abs))});
        }
      }
      sea.restore(checkpoint);
      Object.assign(sea.brain.cut,cut);
      sea.step();
    }
  }
  writeFileSync(folder+(match?'/match':'/practice')+id+'.json',JSON.stringify(rows)+'\n');
}
