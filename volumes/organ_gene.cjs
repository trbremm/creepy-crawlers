/* Fit on development episodes, then load the frozen rule in a separate process. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {worlds}=require('./genome_foragers.cjs');
const {live,expressReplacement}=require('./genome_buds.cjs');
const {makeChooser,motor,digest}=require('./genome_hunger.cjs');
const {step}=require('./organ_swap.cjs');
const frozen=require('./results/genome_hunger.json');
assert.equal(frozen.digest,digest);
const chooser=frozen.lines.find(r=>r.seed===47).best.g;

function episode(w,hungry,g=motor,action='stock',donor=null){
  const trace=[],traffic=[],pulses=[],decisions=[];
  let onset=null, swap=null;
  const trial={start:0,onset:Infinity,chooser:makeChooser(chooser,hungry,'live',decisions),
    regulatorInput(mean){
      traffic.push(mean);
      return donor ? donor[traffic.length-1] : mean;
    }};
  if(action!=='stock') trial.organ=(launch,request)=>{
    const tick=pulses.length;
    if(launch) onset=tick;
    if(request){
      assert.equal(swap,null);
      swap=tick;
    }
    const out=step({tick,side:0,action:request?action:'stay',launch});
    assert.equal(out.side,Number(swap!==null));
    pulses.push(out.pulse);
    return out.pulse;
  };
  live(g,w,'live',null,trace,26,null,trial);
  if(action==='stock'){
    onset=Number.isFinite(trial.onset)?trial.onset:null;
    for(let i=0;i<40;i++) pulses.push(onset!==null && i>=onset && i<onset+4);
  }
  return {swap,traffic,host:{onset,pulses,trace,decisions,end:trial.end}};
}
function category(onset,t){
  if(t===null) return onset===null?'quiet':'missed';
  if(onset===null) return 'falseAlarm';
  return t<=onset?'early':t<onset+4?'active':'late';
}
function first(rule,run){
  const i=run.traffic.findIndex((v,t)=>run.host.trace[t].cells[0]?.id===0 &&
    expressReplacement(rule,v,run.traffic[t-1]??0));
  return i<0?null:i;
}
function score(runs,decide){
  let hits=0,wrong=0;
  for(const run of runs){
    const t=decide(run);
    if(t===null) continue;
    if(category(run.host.onset,t)==='active') hits++; else wrong++;
  }
  return {hits,wrong,score:hits-wrong};
}
function fit(change){
  const runs=worlds(830047,32,true).flatMap(w=>[episode(w,true),episode(w,false)]);
  const candidates=[null];
  for(const polarity of [1,-1]){
    const values=[...new Set(runs.flatMap(r=>r.traffic.map((x,t)=>
      polarity*(change ? x-(r.traffic[t-1]??0) : x))))].sort((a,b)=>a-b);
    for(let i=1;i<values.length;i++) {
      const rule={polarity,threshold:(values[i-1]+values[i])/2};
      if(change)rule.change=true;
      candidates.push(rule);
    }
  }
  const rank=(a,b)=>b.score-a.score || a.wrong-b.wrong;
  const winner=candidates.map(rule=>({rule,...score(runs,r=>first(rule,r))})).sort(rank)[0];
  const ages=Array.from({length:40},(_,age)=>({age,...score(runs,()=>age)}));
  const fixed=[{age:null,...score(runs,()=>null)},...ages].sort(rank)[0];
  const bestAge=ages.sort((a,b)=>b.hits-a.hits)[0];
  return {...(change?{change:true}:{}),seed:830047,pairs:32,motorDigest:digest,controller:47,candidates:candidates.length,
    winner,fixed,bestAge,genome:{...motor,replacement:winner.rule}};
}
function test(record){
  assert.equal(record.motorDigest,digest);
  const g=record.genome;
  assert.deepEqual(g,{...motor,replacement:record.winner.rule});
  const rows=[];
  const seed=record.change?830247:830147;
  for(const [world,w] of worlds(seed,32,true).entries()){
    const fed=episode(w,false);
    for(const hungry of [true,false]){
      const base=hungry?episode(w,true):fed;
      const warm=episode(w,hungry,g,'transfer');
      const cold=episode(w,hungry,g,'cold');
      const twin=episode(w,hungry,g,'transfer',fed.traffic);
      const mute=episode(w,hungry,g,'transfer',Array(40).fill(0));
      for(const r of [warm,twin,mute])assert.deepEqual(r.host,base.host);
      const {onset,trace,end}=base.host, t=warm.swap;
      assert.equal(first(g.replacement,base),t);
      assert.equal(cold.swap,t);
      const status=category(onset,t);
      if(status!=='active')assert.deepEqual(cold.host,base.host);
      else {
        assert.deepEqual(cold.host.trace.slice(0,t+1),trace.slice(0,t+1));
        assert.equal(cold.host.pulses[t],false);
        assert.equal(warm.host.pulses[t],true);
      }
      const turn=trace.findIndex((f,i)=>f.turn!==cold.host.trace[i].turn);
      rows.push({world,hungry,onset,swap:t,status,twin:twin.swap,mute:mute.swap,
        traffic:t===null?null:base.traffic[t],fedTraffic:t===null?null:fed.traffic[t],
        turn:turn<0?null:turn,hit:end.food>0,coldHit:cold.host.end.food>0});
    }
  }
  const count=fn=>rows.filter(fn).length;
  const summary={};
  for(const hungry of [true,false]){
    const bucket=summary[hungry?'hungry':'fed']={};
    for(const s of ['active','early','late','missed','falseAlarm','quiet'])
      bucket[s]=count(r=>r.hungry===hungry && r.status===s);
  }
  for(const [key,get] of Object.entries({local:r=>r.swap,twin:r=>r.twin,mute:r=>r.mute,
    bestAge:()=>record.bestAge.age,fixed:()=>record.fixed.age})){
    const hits=count(r=>category(r.onset,get(r))==='active');
    const wrong=count(r=>get(r)!==null)-hits;
    summary[key]={hits,wrong,score:hits-wrong};
  }
  summary.lostOnSubstitution=count(r=>r.status==='active'&&category(r.onset,r.twin)!=='active');
  summary.changedTurn=count(r=>r.turn!==null);
  summary.lostMeal=count(r=>r.hit&&!r.coldHit);
  summary.gainedMeal=count(r=>!r.hit&&r.coldHit);
  return {seed,pairs:32,summary,rows};
}
function wiring(record){
  // Exercise the nonempty branch on the original development hit only.
  const g=record.genome;
  for(const [world,w] of worlds(record.seed,record.pairs,true).entries()){
    const base=episode(w,true);
    const t=first(g.replacement,base);
    if(category(base.host.onset,t)!=='active')continue;
    const warm=episode(w,true,g,'transfer');
    const cold=episode(w,true,g,'cold');
    const mute=episode(w,true,g,'transfer',Array(40).fill(0));
    const fed=episode(w,false);
    const twin=episode(w,true,g,'transfer',fed.traffic);
    assert.equal(warm.swap,t);
    assert.equal(cold.swap,t);
    assert.equal(mute.swap,null);
    assert.deepEqual(warm.host,base.host);
    assert.deepEqual(twin.host,base.host);
    assert.deepEqual(mute.host,base.host);
    assert.equal(warm.host.pulses[t],true);
    assert.equal(cold.host.pulses[t],false);
    return {developmentOnly:true,seed:record.seed,world,onset:base.host.onset,swap:t,
      mean:base.traffic[t],fedMean:fed.traffic[t],mute:mute.swap,twin:twin.swap,
      transfer:warm.host.pulses.slice(t,t+4),cold:cold.host.pulses.slice(t,t+4),
      firstTurnDifference:base.host.trace.findIndex((f,i)=>f.turn!==cold.host.trace[i].turn)};
  }
  throw Error('Expected the saved development hit');
}
if(process.argv[2]==='fit'){
  const result=fit(process.argv[4]==='--change');
  fs.writeFileSync(process.argv[3],JSON.stringify(result,null,2)+'\n',{flag:'wx'});
  console.log(result.winner,result.bestAge,result.fixed);
}else if(['test','wiring'].includes(process.argv[2])){
  const check=process.argv[2]==='wiring'?wiring:test;
  console.log(JSON.stringify({result:check(JSON.parse(fs.readFileSync(process.argv[3],'utf8')))}));
}
