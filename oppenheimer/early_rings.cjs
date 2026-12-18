"use strict";
const [scans,runs]=JSON.parse(require("fs").readFileSync(0,"utf8"));
const R=require("../docs/two-rings/rings.js");
const words=Array.from({length:15},(_,i)=>i+1);
const pairs=words.flatMap(a=>words.filter(b=>a!==b).map(b=>[a,b]));
const pilot=[[1,2],[4,7],[2,1],[7,4]];
const primary=pairs.map(([a,b])=>R.read(R.ask(R.write(a,b),a))===b);
const cache=new Map();
function ok(g,a,b){
  if(!g) return false;
  const key=Buffer.from(g).toString("base64");
  if(!cache.has(key)) cache.set(key,words.map(q=>R.read(R.ask(g,q))));
  const answers=cache.get(key);
  return answers[a-1]===0 && answers.every((v,i)=>v!==null && (i===a-1 || v!==0));
}
const score=[];
for(const scan of scans){
  for(const arm of ["straight","alternating","open","closed","late"]){
    let correct=0,held=0;
    pairs.forEach(([a,b],i)=>{
      const contact=arm==="open"?1:arm==="closed"||arm==="late"?0:scan[arm][i];
      let g=R.socket(null,[contact],a);
      if(arm==="late") g=R.socket(g,[1]);
      if(primary[i] && ok(g,a,b)){
        correct++;
        if(!pilot.some(([x,y])=>a===x && b===y)) held++;
      }
    });
    score.push({seed:scan.seed,arm,correct,held});
  }
}
const cycles=runs.map(run=>{
  const totals=[0,0,0,0];
  for(let i=0;i<12;i++){
    let g=null;
    for(let j=0;j<4;j++){
      const changed=i>=4 && i<8 && (j===1||j===2);
      const [a,b]=pilot[(i+Number(changed))%4];
      g=R.socket(g,[run.counts[j][i]],j===2?null:a);
      if(ok(g,a,b)) totals[j]++;
    }
  }
  return totals;
});
console.log(JSON.stringify({primary:primary.filter(Boolean).length,score,cycles}));
