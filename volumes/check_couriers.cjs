'use strict';
const assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {live,score,scenes,stock,table,masks}=require('./genome_couriers.cjs');
const frozen=require('./results/genome_couriers.json');
assert.deepEqual(frozen.table,table);assert.deepEqual(frozen.masks,masks);
const seed=810081,tests=scenes(seed,192);
function scramble(packets,field,r){
  const copy=packets.map(row=>row.slice());
  for(let w=0;w<2;w++){
    const events=copy.filter(row=>row[w]);
    const src=field==='time'?copy:events;
    const values=src.map(row=>row[w]);
    for(let i=values.length-1;i>0;i--){
      const j=Math.floor((i+1)*r());
      [values[i],values[j]]=[values[j],values[i]];
    }
    src.forEach((row,i)=>{
      const p=values[i]-1,q=row[w]-1;
      row[w]=field==='time'?p+1:field==='code'?1+p%6+q-q%6:1+q%6+p-p%6;
    });
    const moved=copy.filter(row=>row[w]);
    assert.equal(moved.length,events.length);
    for(const f of [x=>x%6,x=>Math.floor(x/6)]){
      const bag=arr=>arr.filter(row=>row[w]).map(row=>f(row[w]-1)).sort();
      assert.deepEqual(bag(copy),bag(packets));
    }
  }
  return copy;
}
function check(l){
  const g=l.g,r=random(seed+l.seed),train=scenes(81000+l.seed,28);
  assert.equal(score(g,train),l.food);
  const staticMap=Array.from({length:64},(_,i)=>{
    const constant=masks.map((_,k)=>i>>k&1?1:-1);
    return {constant,food:score(g,train,{constant})};
  }).sort((a,b)=>b.food-a.food)[0];
  const rows=[],writers=g.map(()=>({programs:Array(6).fill(0),to:[0,0],both:0,multiple:0,wait:0,spent:0}));
  let first=null;
  for(const [id,world] of tests.entries()){
    const trace=[],food=live(g,world,{},trace),packets=trace.map(t=>t.packets);
    const direct=[];
    assert.equal(live(g,world,{direct:true},direct),food);
    assert.deepEqual(trace,direct);
    assert.equal(live(g,world,{replay:packets}),food);
    for(const [w,stats] of writers.entries()){
      const sent=packets.map(z=>z[w]).filter(Boolean).map(p=>p-1);
      assert(sent.length<=stock);
      for(const p of sent){stats.programs[p%6]++;stats.to[Math.floor(p/6)]++}
      stats.both+=Number(new Set(sent.map(p=>Math.floor(p/6))).size>1);
      stats.multiple+=Number(new Set(sent.map(p=>p%6)).size>1);
      stats.wait+=trace.filter(z=>!z.packets[w]&&z.energy[w]>0).length;
      stats.spent+=sent.length;
    }
    const row={food,blocked:live(g,world,{block:true}),fixedCode:live(g,world,l.code.opt),
      fixedRoute:live(g,world,l.route.opt),regular:live(g,world,{regular:true}),
      staticSign:live(g,world,staticMap)};
    for(const k of ['code','route','time']){
      const replay=scramble(packets,k,r),alt=[];
      row[k]=live(g,world,{replay},alt);
      if(!first&&k==='route'){
        const t=trace.findIndex((e,i)=>e.v.some((v,j)=>v!==alt[i].v[j]));
        if(t>=0)first={id,t,before:trace[t],after:alt[t]};
      }
    }
    rows.push(row);
  }
  const totals={},pairs={};
  for(const k of Object.keys(rows[0])){
    totals[k]=rows.reduce((n,z)=>n+z[k],0);
    pairs[k]=[-1,0,1].map(s=>rows.filter(z=>Math.sign(z.food-z[k])===s).length);
  }
  console.log(l.seed,totals,writers);
  return {seed:l.seed,staticMap,totals,pairs,writers,first,rows};
}
const lines=frozen.lines.map(check);
if(process.argv[2])require('node:fs').writeFileSync(process.argv[2],JSON.stringify({seed,lines})+'\n',{flag:'wx'});
