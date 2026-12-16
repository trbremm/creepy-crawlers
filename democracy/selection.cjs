'use strict';
const {bid,contest}=require('../volumes/claims.cjs');
const assert=require('node:assert/strict');
const fs=require('node:fs');
// Each pair gives a preferred and a rival receptor state.
// Columns are drive, neighbor support, unsuccessful rounds, price, cash.
const lessons=[
  [[4,0,0,4,3],[1,0,0,1,3]],
  [[1,0,0,1,3],[1,0,0,2,3]],
  [[1,1,0,2,3],[1,0,0,1,3]],
  [[1,0,3,2,2],[2,0,0,1,2]],
  [[1,0,0,1,1],[2,0,0,2,1]],
];
function select(revised=false){
  const all=[];
  for(const square of revised?[false,true]:[false])
  for(let drive=0;drive<=6;drive++)for(let neighbors=0;neighbors<=6;neighbors++)
  for(let delay=0;delay<=6;delay++)for(let price=0;price<=6;price++)
  for(let shortfall=0;shortfall<=6;shortfall++){
    const g={drive,neighbors,delay,price,shortfall};
    if(revised)g.square=square;
    if(!lessons.every(([a,b])=>bid(g,...a)>bid(g,...b)))continue;
    if(revised){
      const rivals=[[1,2,0,3],[1,1,0,2],[1,0,0,1]];
      if(![1,2,3,4,5].every(c=>rivals.every(b=>bid(g,4,1,0,5,c)>bid(g,...b,c))))continue;
      if(!['a','z'].every(id=>run(g,[{id,drive:1,parts:['large']},{id:'play',drive:1,parts:['play']}],
        Array(10).fill(1),{large:5},true).some(t=>t.buy.includes('large'))))continue;
    }
    all.push(g);
  }
  const size=g=>Object.values(g).reduce((a,b)=>a+b);
  all.sort((a,b)=>size(a)-size(b));
  return {tested:(revised?2:1)*7**5,passing:all.length,
    ...(revised?{linear:all.filter(g=>!g.square).length}:{}),locus:all[0]};
}
function run(g,requests,grants,prices,renew=false){
  const owned=new Set(), waits=new Map(), trace=[];
  let cash=0;
  for(const grant of grants){
    cash+=grant;
    const active=requests.filter(r=>r.until==null||trace.length<r.until)
      .map(r=>({...r,gap:r.parts.filter(p=>!owned.has(p))})).filter(r=>r.gap.length);
    if(!active.length)break;
    const bids=active.map(r=>{
      const support=active.filter(s=>s!==r && s.gap.some(p=>r.gap.includes(p))).length;
      const price=r.gap.reduce((sum,p)=>sum+(prices[p]??1),0);
      const delay=waits.get(r.id)??0;
      return {id:r.id,price,delay,support,score:bid(g,r.drive,support,delay,price,cash)};
    });
    const best=contest(bids);
    // Check every ordered binary split of this small set against flat selection.
    for(let i=1;i<(1<<bids.length)-1;i++){
      const group=bids.filter((_,k)=>i>>k&1), rest=bids.filter((_,k)=>!(i>>k&1));
      assert.equal(contest([rest,group]),best);
    }
    const buy=cash>=best.price?active.find(r=>r.id===best.id).gap:[];
    for(const p of buy){cash-=prices[p]??1;owned.add(p)}
    assert(cash>=0);
    for(const r of active)waits.set(r.id,r.gap.every(p=>owned.has(p))?0:(waits.get(r.id)??0)+1);
    trace.push({grant,bids,winner:best.id,buy,cash,owned:[...owned].sort()});
    if(renew)owned.delete('play');
  }
  return trace;
}
if(require.main===module){
  if(process.argv[2]==='select')console.log(JSON.stringify(select(process.argv[3]==='revised'),null,2));
  else {
    const jobs=JSON.parse(fs.readFileSync(0,'utf8'));
    console.log(JSON.stringify(jobs.map(j=>run(j.g,j.requests,j.grants,j.prices,j.renew))));
  }
}
