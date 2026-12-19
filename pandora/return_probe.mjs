import {readFileSync} from 'node:fs';
import {returns} from '../volumes/cord-return.mjs';
const {g,body,seed,training,tests}=JSON.parse(readFileSync(0,'utf8'));
const learned=returns(g);
for(const row of training)learned.observe(row[2]);
learned.gap();
const saved=learned.save();
function score(rows){
  const models=[{}, {erase:true},{vent:true}].map(c=>returns(g,saved,{...c,freeze:true}));
  const fixed=Array.from({length:101},(_,k)=>({rate:k/100,pred:rows[0][2],loss:0}));
  const errors=[0,0,0];
  const parts={};
  let previous;
  rows.forEach((r,t)=>{
    const y=r[2];
    if(t>20){
      fixed.forEach(f=>f.loss+=(f.pred-y)**2);
      previous.forEach((v,i)=>errors[i]+=(v.forecast-y)**2);
      const event=rows[t-1][3]?'slip':rows[t-1][4]!==rows[t-2][4]?'first':
          rows[t-2][4]!==rows[t-3][4]?'second':'familiar';
      const a=parts[event]??={n:0,credit:0,loss:0};
      a.n++;a.credit+=previous[0].credit;a.loss+=(previous[0].forecast-y)**2;
    }
    fixed.forEach(f=>f.pred+=f.rate*(y-f.pred));
    previous=models.map(b=>b.observe(y));
  });
  const best=fixed.sort((a,b)=>a.loss-b.loss)[0];
  return {n:rows.length-21,errors,rate:best.rate,oracle:best.loss,parts};
}
console.log(JSON.stringify({body,seed,sites:Object.keys(saved.sites).length,
  known:score(tests.known),new:score(tests.new)}));
