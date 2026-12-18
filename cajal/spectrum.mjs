// Independent recording and interventions at the instant before light.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {advance} from '../docs/kraken/routes.js';
import {rectangles,stretch} from '../kraken/spectrum.mjs';
const modes=[1,2,3,4,6,8,9,11,12,13,16,17];
const sum=a=>a.reduce((x,y)=>x+y,0);
function top(a){
  const abs=a.map(Math.abs);
  return abs.indexOf(Math.max(...abs));
}
export function coefficients(q){
  const w=q.weights, mass=modes.map((_,j)=>(w[2*j]**2+w[2*j+1]**2)**4);
  return w.map((v,k)=>v*mass[k>>1]/sum(mass));
}
function microscope(born,onsets,g){
  const q=structuredClone(born.lobes[6].channel);
  const c=coefficients(q), tape=[];
  for(let t=0;t<124;t++){
    const pulse=Number(onsets.includes(t)),old=q.hold;
    const prev=old.slice();
    advance(q,g,pulse,0);
    if(pulse){
      const add=q.hold.map((v,j)=>v-prev[j]*g.persist);
      const raw=add.map((v,j)=>v*c[j]);
      tape.push({t,rings:q.rings.map(r=>r.slice()),hold:q.hold.slice(),add,raw,
        value:sum(raw),remaining:sum(raw)*g.persist**(123-t),
        driveAfter:sum(q.hold.map((v,j)=>v*c[j]))});
    }
  }
  const full=q.hold.map((_,j)=>sum(tape.map(r=>r.add[j])));
  const diff=full.map((v,j)=>c[j]*(v-q.hold[j]));
  const peak=top(modes.map((_,j)=>Math.hypot(q.weights[2*j],q.weights[2*j+1])));
  const single=top(diff);
  const sets={original:()=>false,full:()=>true,pair:j=>(j>>1)===peak,
    single:j=>j===single,others:j=>(j>>1)!==peak};
  const variants={};
  for(const [name,select] of Object.entries(sets)){
    const hold=q.hold.map((v,j)=>select(j)?full[j]:v);
    const drives=born.lobes.map(l=>sum(coefficients(l.channel).map((v,j)=>v*hold[j])));
    variants[name]={hold,drives};
  }
  return {tape,peak:modes[peak],single,diff,variants};
}
export function inspect({id,school,trial,folder,sea}){
  const archive=JSON.parse(readFileSync('kraken/results/spectrum-v2/transfer'+id+'.json'));
  const gaps=rectangles()[0],lessons=[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,id+1)));
  const records=[];
  for(const world of [1,-1]){
    const born=school(world,gaps,lessons);
    const g=born.plasticity.routes;
    const weights=born.lobes.map(l=>l.channel.weights);
    for(const row of archive.filter(r=>r.name==='live'&&r.world===world)){
      const {bits,onsets,target}=row;
      const trace=microscope(born,onsets,g);
      const replay={};
      const rec={bits,world,target,trace,replay};
      records.push(rec);
      for(const [i,d] of trace.variants.original.drives.entries())
        assert.ok(Math.abs(row.flow[i]-1/(1+Math.exp(-g.gain*d)))<1e-10);
      if(bits!==3&&bits!==6)continue;
      rec.weights=weights;
      let saved;
      const view=name=>(s,t)=>{
        if(t===-1){
          saved=s.save();
          for(const l of saved.lobes)assert.deepEqual(l.channel.hold,trace.variants.original.hold);
        }
        if(t>=0&&t<=3){
          const layers=s.brain.lobes.map(l=>l.mantle.map(v=>v.slice()));
          (replay[name].steps??=[]).push({t,layers,torque:s.cmd.torque.map(a=>[...a]),
            suction:s.cmd.suck.map(a=>[...a]),cortex:s.brain.lobes.map(l=>[...l.history[0]])});
        }
      };
      for(const [name,v] of Object.entries(trace.variants)){
        if(bits===6&&name!=='original')continue;
        const intact=name==='original';
        replay[name]={};
        const fork=intact?born:structuredClone(saved);
        if(!intact)for(const l of fork.lobes)l.channel.hold=v.hold.slice();
        const {before,...out}=trial(null,intact?120:0,{school:fork,onsets:intact?onsets:[],
          lag:intact?4:0,angle:1.14,r:1.53,audit:true,observe:view(name)});
        assert.deepEqual(before,[...saved.q,...saved.v]);
        if(intact)for(const key of ['first','at','flow','held'])assert.deepEqual(out[key],row[key]);
        for(const [i,d] of v.drives.entries())assert.ok(Math.abs(out.flow[i]-1/(1+Math.exp(-g.gain*d)))<1e-10);
        Object.assign(replay[name],out);
      }
      if(bits===3){
        rec.local=[];
        const sites=[[],...Array.from({length:8},(_,i)=>[i]),...[0,1,2,3].map(i=>[i,7-i])];
        for(const lobes of sites){
          const fork=structuredClone(saved);
          for(const i of lobes)fork.lobes[i].channel.hold=trace.variants.pair.hold.slice();
          const out=trial(null,0,{school:fork,onsets:[],lag:0,angle:1.14,r:1.53});
          const {first,at,held,flow}=out;
          for(let i=0;i<8;i++)assert.equal(flow[i],replay[lobes.includes(i)?'pair':'original'].flow[i]);
          if(!lobes.length)for(const key of ['first','at','held'])assert.equal(out[key],replay.original[key]);
          rec.local.push({lobes,first,at,held,flow});
        }
      }
      console.log(id,world,bits,trace.peak,trace.single,Object.values(replay).map(r=>[r.first,r.held]));
    }
  }
  writeFileSync(folder+'/trace'+id+'.json',JSON.stringify(records)+'\n');
}
