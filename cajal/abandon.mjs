import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {tank} from '../docs/kraken/feeding.js';
import {rectangles,stretch} from '../kraken/spectrum.mjs';

export function run({id,school,sea,folder}){
  const gaps=rectangles()[0],rate=id+1;
  const born=school(1,gaps,[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,rate))));
  const archive=JSON.parse(readFileSync('kraken/results/forage-v1/long-live'+id+'.json'));
  const boundary=[32,40,32][id],data=[];
  sea.restore(born);
  sea.brain.cut.lock=true;
  const net=Boolean(sea.plasticity.routes.retention.taste.unit);
  sea.brain.cut.noReserveCredit=true;
  const life=tank(sea,{rate,rounds:boundary,orientation:-1,calories:.15});
  const forks=[];
  while(!life.done()){
    life.step();
    const t=sea.t-born.t;
    if(t===(boundary-8)*241||t===boundary*241)forks.push([t/241,sea.save()]);
  }
  delete sea.sense;
  assert.deepEqual(life.result().timeline,archive.timeline.slice(0,boundary));
  for(const [k,state] of forks){
    const old=archive.timeline[k-1].rule;
    if(net&&k!==boundary)continue;
    for(const mode of net?['full','double','repeat']:['original','full','double','fixed','doubleFixed','decay']){
      for(const change of mode==='repeat'?[true]:[false,true]){
        sea.restore(state);
        if(mode!=='original')sea.energy=1;
        const fixed=mode.toLowerCase().includes('fixed');
        Object.assign(sea.brain.cut,{lock:true,noGlandLearning:fixed,noReserveCredit:mode==='repeat'});
        const lab=tank(sea,{rate,rounds:8,orientation:change?-old:old,calories:.15});
        // Charge the extra variable work inside the tank's energy accounting.
        const step=sea.step.bind(sea),sense=sea.sense;
        if(mode.startsWith('double'))sea.step=()=>{
          step();
          sea.energy=Math.max(0,sea.energy-.00007*sea.effort);
        };
        // Preserve the taste event and passive turnover, remove signed updates.
        if(mode==='decay')sea.sense=()=>{
          const s=sense();
          return s.taste?{...s,taste:Array(8).fill(0)}:s;
        };
        const cells=[],events=[];
        if(net){
          const observe=sea.sense;
          sea.sense=()=>{
            const s=observe();
            if(s.taste){
              const contacts=sea.brain.lobes.map(l=>l.retention);
              events.push({n:cells.length,mask:s.taste.map(Math.abs),
                eligible:contacts.map(c=>c.eligible),delta:contacts[0].depletion-s.depletion});
            }
            return s;
          };
        }
        while(!lab.done()){
          const t=(sea.t-state.t)%241;
          lab.step();
          if(t===0){
            const lobes=sea.brain.lobes;
            if(net)events.push({n:cells.length+1,phase:lobes.map(l=>l.retention.phase),
              ...(cells.length?{}:{weights:lobes.map(l=>l.retention.w)})});
            cells.push(lobes.map(({retention:c})=>c.phase.reduce((s,v,j)=>s+v*c.w[j],0)));
          }
        }
        delete sea.sense;
        delete sea.step;
        const result=lab.result();
        if(mode==='original'&&change)assert.deepEqual(result.timeline.map(r=>({...r,k:r.k+k})),
          archive.timeline.slice(k,k+8));
        data.push({k,old,mode,change,cells,...(net?{events}:{}),...result});
        console.log(id,k,mode,change,result.timeline.map(r=>r.result).join(''),result.final.toFixed(3));
      }
    }
  }
  writeFileSync(folder+'/body'+id+'.json',JSON.stringify(data)+'\n');
}
