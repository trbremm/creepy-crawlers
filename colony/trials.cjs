'use strict';
const assert=require('node:assert/strict');
const {session,run,read,rows,anatomy}=require('../docs/colony/colony.js');
const bits=[0,0,0], first=[0,1,0];
const liar={id:'M',gene:'11',offer:true}, silent={id:'N',gene:'10',online:false,offer:true};
const same={id:'S',gene:'01',offer:false}, good={id:'K',gene:'10',offer:true};
const twin={...good,id:'T',offer:false};
const providers=[silent,same,liar,good,twin];
const trials={};
function keep(name,opts){
  return trials[name]=run({providers,bits,...opts});
}
function vector(tree,n=3){return rows(n).map(b=>read(tree,b)).join('')}
const direct=rows(3).map(bits=>run({bits,mode:'off'}).value).join('');
assert.equal(direct,'01111101');
if(process.argv[2]==='nested'){
  const gene=JSON.parse(require('fs').readFileSync(0,'utf8'));
  const opts={bits:[0,0,0,0,0],scale:2,providers:[
    {id:'F',gene:['0111','x','z']},{id:'J',gene}]};
  const nested=keep('nested',opts);
  assert.equal(nested.link,'J');
  keep('nestedWarm',{...opts,link:'J'});
  keep('nestedLost',{...opts,providers:[],link:'J'});
  keep('nestedShort',{...opts,budget:nested.cost-1});
  assert.equal(trials.nestedShort.value,null);
  // No helper and no correct resident. A bounded shelf search supplies
  // candidates in lexical order after two failed requests.
  const gap={scale:3,bits:[0,0,1],providers:[same]};
  for(const name of ["gap1","gap2"]) assert.equal(keep(name,gap).value,null);
  const local=rows(2).map((r,i)=>({id:"L"+i,gene:r.join("")}));
  const fresh=keep("postWithdrawal",{...gap,providers:local});
  assert.equal(fresh.link,"L2");
  const source=structuredClone(fresh.genome);
  source[1][1][2]="w";
  source[2]="v";
  const body=[source,"0111",anatomy[1][2],rows(3).map(b=>[...b,0,1,0])];
  const both=keep("groups",{...opts,bits:[0,0,0,0,1,0],scale:4,body});
  assert.equal(both.link,"J");
  console.log(JSON.stringify(trials));
  process.exit();
}
keep('manual',{providers:[good],mode:'manual'});
keep('advert',{mode:'advert'});
keep('masked',{tests:[bits,[0,1,1]]});
const acquired=keep('full',{});
assert.equal(vector(trials.masked.genome),'11111111');
assert.equal(vector(acquired.genome),'11010111');
const link=acquired.link;
keep('warm',{link,bits:first});
keep('exchange',{providers:[twin,liar,silent,good]});
keep('thin',{budget:acquired.cost-1});
keep('removed',{link,providers:[],bits:first});
const swapped=[{...liar,id:link},{...good,id:'M'}];
keep('stale',{link,providers:swapped,bits:first,adapt:false});
keep('repair',{link,providers:swapped,bits:first});
keep('maskedStale',{link,providers:swapped,bits:[0,1,1]});
assert.equal(trials.stale.value,1);
assert.equal(trials.repair.value,0);
assert.equal(trials.exchange.link,'T');
assert.equal(trials.thin.value,null);
assert.equal(trials.removed.value,null);
keep('helper',{providers:[{...good,id:'nursery'}]});
keep('simple',{providers:[good]});
keep('stopEarly',{providers:[liar,good],budget:3});
keep('unnecessary',{bits:[0,1,1]});
const s=session([good,silent,{...liar,unsure:true}],{limit:3});
const a=s.ask('K',[0]);assert(s.valid(a));
s.reset();assert(!s.valid(a));
assert.equal(s.ask('N',[1]).status,'decline');
assert.equal(s.ask('M',[1]).status,'uncertain');
const b=s.ask('K',[1]);assert(s.valid(b));
assert.equal(s.ask('K',[0]).status,'budget');
s.close();assert(!s.valid(b));assert.throws(()=>s.ask('K',[0]));
// Exhaust all offer orders, neither a preferred name nor an advertised label is necessary.
function* permute(ps){
  if(!ps.length) yield [];
  for(const p of ps) for(const tail of permute(ps.filter(q=>q!==p))) yield [p,...tail];
}
const orders={};
for(const mode of ['advert','probe']){
  const scores=[];
  for(const ps of permute(providers)){
    const r=run({bits,mode,providers:ps});
    scores.push([vector(r.genome)==='11010111',r.cost]);
  }
  orders[mode]={correct:scores.filter(x=>x[0]).length,total:scores.length,
    calls:scores.reduce((a,x)=>a+x[1],0)};
}
assert.equal(orders.probe.correct,120);
assert.equal(orders.advert.correct,60);
const blind=structuredClone(anatomy[0]);
blind[2][0]="1111";
assert.equal(keep("blindJudge",{body:blind}).cost,0);
console.log(JSON.stringify({direct,providers,trials,orders,session:s.events,anatomy}));
