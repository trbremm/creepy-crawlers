import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {charge,readSkin} from '../docs/kraken/touch_trace.mjs';
import {forecast,propagate} from '../docs/kraken/surf.mjs';
import mendel from '../mendel/kraken_routes.cjs';
const folder=process.argv[2],linearPool=process.argv.includes('--linear');
const {plasticity}=mendel.read(JSON.parse(readFileSync(folder+'/genome.json')));
const {surf:sheet,touchTrace:g}=plasticity;
const range=n=>Array.from({length:n},(_,i)=>i);
const start=()=>range(8).map(()=>({surf:sheet.sites.map(()=>0)}));
const forms=[[0],range(7),[0,3,6],[0,2,6],[0,4,6]];
const extra=[range(5),range(9),[0,2,4],[0,4,8],[0,2,5],[0,3,7]];
function permute(a){
  return a.length?a.flatMap(v=>permute(a.filter(x=>x!==v)).map(b=>[v,...b])):[[]];
}
function sample(lobes,i,j,taps,phase){
  const skin=lobes[i].skin??=range(8).map(()=>g.sites.map(()=>0));
  for(let k=0;k<10;k++)for(let q=0;q<8;q++){
    skin[q]=charge(g,skin[q],Number(q===j&&taps.includes(k-phase)),k);
  }
  // With the seam closed, silent arms at zero are independent.
  const touch=[range(8).fill(0)];
  readSkin({lobes:[lobes[i]],plasticity,cut:{isolateSurf:true,linearPool}},g,touch);
  assert.equal(touch[0][j],Number(taps.length>0));
  return sheet.bank.map(b=>lobes[i].surf[b.output]);
}
const blank=range(8).map(()=>range(sheet.bank[0].inlet.length).fill(0));
function rest(lobes){
  for(let t=0;t<128;t++){
    for(const l of lobes)forecast(sheet,l,blank);
    propagate(sheet,lobes,{});
  }
}
function exam(lobes,arm,order,tests){
  return tests.map((form,k)=>{
    const y=4+order[tests===forms?Math.min(k,3):1+Math.floor(k/2)];
    const out=sample(structuredClone(lobes),arm,4,form,tests===forms?2:1);
    const margin=out[y]-Math.max(...out.filter((_,i)=>i!==y));
    return {y,margin,peak:Math.max(...out),ok:margin>1e-10};
  });
}
function triples(lobes,order,j=4){
  const cases=[];
  for(let a=1;a<=5;a++)for(let b=a+2;b<=7;b++)for(let c=b+2;c<=9;c++){
    const even=c-b===b-a;
    const out=sample(structuredClone(lobes),4,j,[a,b,c],0);
    const y=j+order[even?2:3];
    const peak=out.indexOf(Math.max(...out));
    cases.push({a,b,c,even,peak,y,ok:peak===y&&out.filter(x=>Math.abs(x-out[y])<1e-10).length===1});
  }
  return cases;
}
const rows=[];
for(const order of permute([-2,-1,1,2])){
  const lobes=start();
  for(let n=0;n<128;n++){
    for(const turn of range(4)){
      const k=(n+turn)%4;
      sample(lobes,0,3,forms[k===3&&n%4>=2?4:k],n%2?1:3);
      sample(lobes,0,3+order[k],forms[0],5);
      sample(lobes,0,3,[],0);
      sample(lobes,0,3,[],0);
    }
    if(![1,4,16,128].includes(n+1))continue;
    const fork=structuredClone(lobes);
    rest(fork);
    const row={order,n:n+1,normal:exam(fork,4,order,forms),fresh:exam(fork,4,order,extra)};
    if(n===127){
      row.triples=triples(fork,order);
      if(g.pool?.balanced)row.moved=[2,3,5].map(j=>({j,tests:triples(fork,order,j)}));
      const rescue=start();
      rescue[4]=fork[4];
      assert(rescue[0].surf.every(v=>v===0));
      rest(rescue);
      row.relay=exam(rescue,0,order,forms);
    }
    rows.push(row);
  }
}
writeFileSync(folder+(linearPool?'/linear.json':'/stream.json'),JSON.stringify(rows)+'\n');
