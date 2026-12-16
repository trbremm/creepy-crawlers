/* node volumes/hive_curiosity.cjs [train NEW.json | play seed source layout tick] */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {develop,signal,words,fields,quantize,T,vary}=require('./genome_colonies.cjs');
const {Port,symbol,translate,execute}=require('./genome_transcripts.cjs');
const seeds=[11,29,47], unit=[1,1], gains=[[.65,1.35],[1.35,.65],[.7,.7],[1.2,1.2]];
const onset=5;
function trace(net,a,b,[x,y],tick,cut={}){
  return signal(net,[a,0],{points:fields,amp:[x,0],
    pulse:{tick,point:fields[1],value:b*y}},cut);
}
function ask(code,row){
  const port=new Port();
  port.install(code,T);
  let reply;
  row.forEach((v,t)=>{reply=port.step(t,t,v)});
  return reply;
}
// Fit the inherited transcript inside each candidate, then select the parent.
// Rank by worst signed margin. No world labels reach the deployed Port.
function fit(rows,start){
  let best={margin:-Infinity};
  for(let i=start;i<T;i++)for(let j=i;j<T;j++){
    for(const op of [32,33,34])for(const sign of [1,-1]){
      const margin=Math.min(...rows.map((row,k)=>{
        const x=row[i],y=row[j], [a,b]=words[k];
        return a*b*sign*(op===32?(x+y)/2:op===33?(x-y)/2:x*y);
      }));
      if(margin>best.margin)best={margin,code:[i,j,op,...(sign<0?[35]:[]),36]};
    }
  }
  assert.equal(Math.min(...rows.map((row,k)=>ask(best.code,row)*words[k][0]*words[k][1]))||0,quantize(best.margin));
  return best;
}
function train(seed){
  const rng=random(seed), changes=[];
  let winner;
  for(let n=0;n<300;n++){
    const g=vary(rng,n%30<5?undefined:winner.g),net=develop(g);
    const rows=words.map(([a,b])=>trace(net,a,b,unit,onset));
    const late=fit(rows,onset);
    if(!winner||late.margin>winner.late.margin){
      winner={g,late,free:fit(rows,0)};
      changes.push({n,...winner});
    }
  }
  return {seed,changes};
}
function score(cases){
  let useful=0,silent=0,bits=0;
  for(const {a,b,q} of cases){
    useful+=Number(q===a*b);
    silent+=Number(q===0);
    for(const [truth,noise] of words){
      // A silent port purchases nothing and receives no credit.
      const reply=q===0?0:q*b===a?truth:noise;
      bits+=Number(reply===truth);
    }
  }
  return {useful,silent,queries:cases.length,bits,worlds:4*cases.length};
}
function audit({seed,changes}){
  const {g,late,free}=changes.at(-1),net=develop(g);
  const cases=(amps,tick=onset,mode='normal')=>amps.flatMap(amp=>words.map(([a,b])=>{
    // Swapping the entire prefix (including all pending delays) is equivalent
    // to replaying the donor through the common suffix in this deterministic net.
    const early=mode==='erase'?0:mode==='swap'?-a:a;
    const row=trace(net,early,b,amp,tick,{cross:mode==='cut'});
    return {a,b,amp,row,q:ask(late.code,row)};
  }));
  const trained=cases([unit]),test=cases(gains),swap=cases(gains,onset,'swap');
  for(const [i,c] of test.entries()){
    const opposite=test[i^3],sameLayout=test[i^2];
    assert.equal(c.a*c.b,opposite.a*opposite.b);
    assert.equal(sameLayout.b,c.b);
    assert.equal(sameLayout.a,-c.a);
    assert.deepEqual(swap[i].row,sameLayout.row);
    c.row.forEach((v,t)=>assert.ok(v+opposite.row[t]===0));
  }
  const first=changes[0];
  const control=f=>score(test.map(c=>({...c,q:f(c)})));
  const byTime={};
  for(const tick of [4,6,7,8])byTime[tick]=score(cases(gains,tick));
  return {seed,program:late.code.map(symbol),free:free.code.map(symbol),
    firstMargin:first.late.margin,margin:late.margin,groups:net.groups.length,
    training:score(trained),test:score(test),unrestricted:control(c=>ask(free.code,c.row)),
    direct:control(c=>c.a*c.b),current:control(c=>c.b),
    swap:score(swap),erase:score(cases(gains,onset,'erase')),
    cut:score(cases(gains,onset,'cut')),byTime,trained,testRows:test};
}
function read(reader,row){
  const program=translate(reader.code);
  const raw=execute(program,program.taps.map(t=>t.sign*row[t.at]));
  assert.equal(quantize(raw),ask(reader.code,row));
  return quantize(raw*reader.gain);
}
function calibrate(line){
  const {g,late}=line.changes.at(-1),net=develop(g);
  const gain=[1,2,4,8,16,32,64].find(n=>late.margin*n>=.16)??1;
  const reader={code:late.code,gain};
  const fresh=[[.8,.8],[.8,1.1],[1.1,.8],[1.1,1.1]];
  function probe(n,tick=5,mode='normal',amps=fresh){
    return score(amps.flatMap(amp=>words.map(([a,b])=>{
      const early=mode==='erase'?0:mode==='swap'?-a:a;
      const row=trace(net,early,b,amp,tick,{cross:mode==='cut'});
      return {a,b,q:read({...reader,gain:n},row)};
    })));
  }
  return {seed:line.seed,g,reader,old:probe(gain,5,'normal',gains),
    original:probe(1),double:probe(2),fresh:probe(gain),
    cut:probe(gain,5,'cut'),erase:probe(gain,5,'erase'),swap:probe(gain,5,'swap'),
    delayedOriginal:probe(1,6),delayed:probe(gain,6)};
}
const [mode,file,...args]=process.argv.slice(2);
if(mode==='train'){
  const lines=seeds.map(train);
  fs.writeFileSync(file,JSON.stringify({lines,reports:lines.map(audit)})+'\n',{flag:'wx'});
}else{
  const {lines,reports}=require('./results/hive_curiosity.json');
  assert.deepEqual(lines.map(l=>l.seed),seeds);
  if(mode==='calibrate'){
    fs.writeFileSync(file,JSON.stringify(lines.map(calibrate))+'\n',{flag:'wx'});
  }else if(mode==='play'){
    const [a,b,tick]=args.map(Number);
    assert([1,-1].includes(a)&&[1,-1].includes(b)&&Number.isInteger(tick)&&tick>0&&tick<T);
    const {g,reader}=require('./results/hive_sensitivity.json').find(l=>l.seed===Number(file));
    const row=trace(develop(g),a,b,unit,tick);
    console.log(reader.code.map(symbol),row.map(v=>+v.toFixed(3)));
    const q=read(reader,row);
    console.log({original:ask(reader.code,row),gain:reader.gain});
    console.log({button:q,source:q*b,reliable:a,outcome:!q?'silent':q*b===a?'informative':'noise'});
  }else{
    const tuned=require('./results/hive_sensitivity.json');
    assert.deepEqual(lines.map(calibrate),tuned);
    for(const [i,line] of lines.entries()){
      const result=audit(line);
      assert.deepEqual(JSON.parse(JSON.stringify(result)),reports[i]);
      const {trained,testRows,...summary}=result;
      console.log(summary);
    }
  }
}


