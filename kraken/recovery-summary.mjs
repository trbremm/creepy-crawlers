import {readFileSync,writeFileSync} from 'node:fs';
const get=name=>JSON.parse(readFileSync('kraken/results/'+name+'.json'));
const tests=get('recovery'),third=get('third-tip'),paths=get('arrival');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const data={};
const hist=x=>x.reduce((o,n)=>{o[n]=(o[n]||0)+1;return o;},{});
for(const {label,panel} of tests){
  const first=+(!panel[0].gaps[0]);
  const recover=(key,tol)=>panel.map(r=>Math.max(first,1+r.gaps.findLastIndex(g=>g&&(key===1?Math.abs(1-g[key]):g[key])>tol)));
  data[label]=[recover(0,.1),recover(0,.05),recover(0,.15),recover(1,.1),recover(2,.1)];
  console.log(label,...data[label].map(x=>JSON.stringify(hist(x))));
}
const reference=mean(third[0].panel.map(x=>x.solo));
for(const {shift,panel} of third){
  const abs=panel.map(x=>2+x.curve.findLastIndex(y=>y*x.solo>.1*reference));
  data['shift'+shift]=[panel.map(x=>x.recovery),abs];
  const high=panel.filter(x=>third[0].high.includes(x.t));
  console.log(shift,reference, hist(abs),hist(panel.map(x=>x.recovery)),...['solo','absolute','error'].map(k=>mean(high.map(r=>r[k]))));
}
data.beats=tests[0].panel.map(r=>r.b);
data.routes=paths.filter(r=>r.size===.22).slice(0,4).map(({a,b})=>{
  const set=paths.filter(r=>r.a===a&&r.b===b&&r.size===.22);
  return [a,b,set[0].err.map((_,i)=>mean(set.map(r=>r.err[i])))];
});
writeFileSync('docs/kraken/recovery-data.js','const recoveryData='+JSON.stringify(data)+';\n');
