const rows=require('./replay.json');
for(const group of ['old','new']){
  for(let j=0;j<5;j++){
    const tests=rows.filter(r=>r.group===group).map(r=>r.steps[j]);
    const sum=k=>tests.reduce((s,r)=>s+r[k],0);
    console.log(group,tests[0].name,sum('rises'),sum('bad'),Math.sqrt(sum('error')/sum('rises')).toFixed(4),Math.sqrt(sum('energy')/sum('quiet')).toFixed(6));
  }
}
for(const name of ['straight','geometric','s1','s2','s3']){
  const live=require('./'+name+'-live.json');
  const pass=live.map(r=>r.results.filter(v=>v.pass).length);
  const mean=live[0].results.reduce((s,r)=>s+r.capture,0)/12;
  console.log(name,pass,'safe',live.flatMap(r=>r.results).filter(v=>v.safe).length,'mean capture',mean);
}
