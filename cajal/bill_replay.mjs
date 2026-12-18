// Offline only. Keep the recorded arm, grip time and calories unchanged.
// Change just the variable work written into the gland at a contact.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {rectangles,stretch} from '../kraken/spectrum.mjs';
import {word} from '../kraken/retention.mjs';
import {channel,advance} from '../docs/kraken/routes.js';

export function replay({id,school,sea,folder}){
  const gaps=rectangles()[0],rate=id+1;
  const born=school(1,gaps,[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,rate))));
  const g=sea.plasticity.routes,gene=g.retention,taste=gene.taste;
  const data=JSON.parse(readFileSync(folder+'/body'+id+'.json'));
  const scores=[];
  for(const r of data.filter(r=>r.mode!=='repeat')){
    for(const price of [1,2,0,'twice','sign','passive']){
      const actual=r.mode==='full'?1:2;
      let w,phase,flips='',doses=[];
      for(const e of r.events){
        const row=r.timeline[e.n-1];
        if(e.phase){
          w??=e.weights;
          phase=e.phase;
          const cells=w.map((a,i)=>a.reduce((s,v,j)=>s+v*phase[i][j],0));
          const signal=cells.reduce((a,b)=>a+b,0);
          const level=gene.short+(1-gene.short)/(1+Math.exp(-gene.slope*signal));
          if(price===actual){
            assert.deepEqual(cells,r.cells[e.n-1]);
            assert.equal(level,row.retention);
          }
          if(!row.flow){flips+='?';continue;}
          const pulses=word(row.bits,rate,0);
          const flow=[1,6].map(i=>{
            const q=channel(g);
            q.weights=born.lobes[i].channel.weights;
            for(let t=0;t<=124;t++)advance(q,g,Number(pulses.includes(t)),0,{lock:true},0,level);
            if(price===actual)assert.ok(Math.abs(q.flow-row.flow[i])<1e-10);
            return q.flow;
          });
          const d=(flow[1]-flow[0])*row.edible*(r.change?-1:1);
          flips+=d>0?'O':d<0?'N':'?';
        }else{
          const base=.00003*(125+row.at);
          const work=((row.intake??0)-e.delta-base)/actual;
          assert.ok(work>=-1e-9);
          const delta=price==='passive'?0:price==='twice'?2*e.delta:
            price==='sign'?Math.sign(e.delta)*taste.unit:e.delta+(actual-price)*work;
          doses.push({n:e.n,delta,work});
          w=w.map((a,i)=>{
            const value=e.mask[i]*delta/taste.unit;
            const update=taste.rate*value*e.eligible[i];
            return a.map((v,j)=>Math.max(-2,Math.min(2,v*(1-taste.turnover)+update*phase[i][j])));
          });
        }
      }
      scores.push({change:r.change,actual,price,flips,doses});
    }
  }
  writeFileSync(folder+'/replay'+id+'.json',JSON.stringify(scores)+'\n');
  console.log(id,scores.map(s=>s.flips).join(' '));
}
