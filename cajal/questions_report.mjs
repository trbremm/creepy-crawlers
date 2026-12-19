// Compare the same fork age and omission protocols across genome versions.
import {readFileSync,mkdirSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const out='kraken/results/questions-v1';
mkdirSync(out,{recursive:true});
const summary={};
for(const v of ['general','generalAdapt']){
  const {groups,lag,cues}=JSON.parse(readFileSync(process.argv[2]+'/'+v+'0.json'));
  const r=summary[v]={};
  for(const test of ['live','common']){
    const s=r[test]={};
    for(const [name,g] of Object.entries(groups)){
      const drops=g.training.flatMap((x,i)=>x.h-g.training[i+1]?.h>.29?[i]:[]);
      assert.deepEqual(drops,g.meals);
      const trace=g.probes[test],curve=trace.map(x=>x.delta);
      assert.ok(curve.every(Number.isFinite));
      s[name]={meals:g.meals.map((t,i)=>t-cues[i]),due:curve[lag],
        peakTick:curve.indexOf(Math.max(...curve)),peak:Math.max(...curve),
        curve:curve.map(x=>+x.toPrecision(7))};
      if(name==='paired')s.cutDue=trace[lag].cut;
    }
    s.margin=s.paired.due-Math.max(s.empty.due,s.jitter.due);
    console.log(v,test,s.paired.due,s.paired.peakTick,s.cutDue,s.margin);
  }
}
writeFileSync(out+'/summary.json',JSON.stringify(summary,null,2)+'\n');
