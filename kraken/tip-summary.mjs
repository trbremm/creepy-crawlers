import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const rows=JSON.parse(readFileSync('kraken/results/two-tips.json'));
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const data={};
for(const mode of ['live','fixed','join']){
  const sets=[0,1,-1].map(q=>rows.filter(r=>r.mode===mode&&r.q===q));
  const result=data[mode]={};
  for(const key of ['motor','field','motorSolo','tip']){
    if(!sets[0][0][key])continue;
    const groups=result[key]=[];
    for(const beat of [-1,0,1,2,3,4,5,573]){
      const [base,a,d]=sets.map(set=>set.filter(r=>beat===573?r.t===573:beat===-1||r.b===beat));
      const delta=r=>r[key][0]-r[key][1];
      const ratio=r=>Math.max(...r[key])/Math.min(...r[key]);
      const flips=a.filter((r,i)=>{
        assert.equal(r.t,d[i].t);
        return delta(r)*delta(d[i])<0;
      });
      const strong=flips.filter(r=>ratio(r)>=1.5&&ratio(d[a.indexOf(r)])>=1.5);
      const stats={n:a.length,flips:flips.length,strong:strong.length,
        ahead:flips.filter(r=>delta(r)>0).length,
        means:[base,a,d].map(set=>[0,1].map(i=>mean(set.map(r=>r[key][i]))))};
      groups.push(stats);
      if(beat===-1)console.log(mode,key,JSON.stringify(stats));
      if(mode==='live'&&key==='motor'&&beat>=0)console.log(beat,stats.flips,stats.strong,stats.ahead);
    }
  }
}
for(const mode of ['live','fixed']){
  const set=rows.filter(r=>r.mode===mode);
  for(const key of ['motor','field']){
    const ratios=set.flatMap(r=>r[key].map((x,i)=>x/r[key+'Solo'][i]));
    console.log(mode,key,ratios.length,ratios.filter(v=>v<1).length,mean(ratios));
  }
}
writeFileSync('docs/kraken/tip-data.js','const tipData='+JSON.stringify(data)+';\n');
