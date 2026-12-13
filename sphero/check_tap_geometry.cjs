const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'), W=require('../docs/bolt/tapear-weights.js').hard;
const K=global.Knocks=require('../docs/frankenbolt/listening.js');
require('../docs/frankenbolt/parts.js');require('../docs/frankenbolt/live.js');
const {Listener,example,words,ticks}=K;
const frames=require('./results/tap_geometry_ear.json');
const names=Object.keys(words);
const four={here:'SSS',stop:'SMS',again:'SLS',me:'MMM'};
const bad={here:'SSSS',stop:'SSSM',again:'SSMS',me:'SMSS'};
const summary={};
function train(code,seed,throughEar=false){
  const r=ear.rng(seed), line=new Listener(Object.values(code)[0].length+1);
  let id=seed*100;
  for(const [name,w] of Object.entries(code))for(let j=0;j<(seed?9:1);j++){
    let ps=example(w,seed?50:0,r);
    if(throughEar){
      const a=ear.record('phrase',0,id++,null,ps.map(t=>1.2+t/1000));
      ps=ear.listen(W,a.rows).pulses.map(t=>t*1000);
    }
    line.teach(name,ps);
  }
  return line;
}
function describe(line){
  return {length:line.sites.length,labels:[...line.branches.values()].map(({label,count,contacts})=>({label,count,contacts}))};
}
// Independent reference enumerates all missing positions and aligns by time shift.
function reference(line,ps,interior=true){
  const ts=ticks(ps), labels=new Set();
  for(const b of line.branches.values()){
    const n=b.contacts.length;
    for(let i=-1;i<n;i++){
      if(!interior && i>0 && i<n-1)continue;
      const c=b.contacts.filter((_,k)=>k!==i).reverse();
      if(c.length!==ps.length)continue;
      const shift=ts.map((t,j)=>t+c[j]);
      if(Math.max(...shift)-Math.min(...shift)<=K.width)labels.add(b.label);
    }
  }
  return labels.size===1?[...labels][0]:null;
}
function score(key,target,answer){
  const s=summary[key]??=[0,0,0];
  s[!answer?2:target===answer?0:1]++;
}
const batches=[8141,8663,9049], models={};
const learned={},sensed={};
for(const [i,b] of batches.entries()){
  learned[b]=train(words,1771+i);
  sensed[b]=train(words,1971+i,true);
  models[b]={line:describe(learned[b]),sensor:describe(sensed[b])};
}
for(const [kind,code] of Object.entries({bad,four,words})){
  const fixed=train(code,0);
  for(const [label,w] of Object.entries(code)){
    const full=example(w);
    for(let i=0;i<full.length;i++){
      const ps=full.filter((_,j)=>i!==j).map(t=>t+3123);
      const ans=fixed.hear(ps).answer;
      score(kind+' clean',label,ans);
      assert.equal(ans,reference(fixed,ps));
      if(kind==='words'){
        assert.equal(ans,label);
        score('endpoint only '+(i===0||i===4?'edge':'middle'),label,reference(fixed,ps,false));
      }
    }
  }
  const rng=ear.rng(777771);
  for(let trial=0;trial<100;trial++)for(const [label,w] of Object.entries(code)){
    const full=example(w,50,rng);
    for(let i=0;i<full.length;i++){
      const ps=full.filter((_,j)=>j!==i);
      score(kind+' jitter',label,fixed.hear(ps).answer);
    }
  }
}
const fixed=train(words,0);
const swapped=new Listener();
names.forEach((name,i)=>swapped.teach(names[(i+1)%4],example(words[name])));
for(const {batch:b,d,ps,ms,loss,name} of frames){
  const key=d+' '+(!name?'control':loss===-1?'intact':'missing');
  const line=learned[b], y=line.hear(ps).answer;
  assert.equal(reference(line,ps),y);
  score(key+' grown',name,y);
  score(key+' fixed',name,fixed.hear(ps).answer);
  score(key+' sensed',name,sensed[b].hear(ps).answer);
  if(!name||loss===-1)continue;
  score(key+' batch '+b,name,y);
  score(key+' word '+name,name,y);
  score(key+' heard '+Math.min(ps.length,6),name,y);
  score(key+' intended',name,line.hear(ms).answer);
  score(key+' labels shifted',name,swapped.hear(ps).answer);
  score(key+' intact control',name,ps.length===5?y:null);
  score(key+' adjacent only',name,reference(line,ps,false));
}
const world=new Franken.World('position');
const line=world.growEar();
const pulse=example(words.stop).filter((_,j)=>j!==2);
assert.equal(world.hearWord(pulse).answer,null);
for(const [name,w] of Object.entries(words))line.teach(name,example(w));
assert.equal(world.hearWord(pulse).answer,'stop');
assert.equal(world.tick(true).drive,0);
for(let i=1;i<8;i++)world.tick(false);
assert.equal(world.hearWord(example(words.here).slice(1)).answer,'here');
assert(world.tick(true).drive>0);
assert.equal(world.growEar().hear(pulse).answer,null);
console.log(JSON.stringify(models));
for(const [k,v] of Object.entries(summary))console.log(k,v.join('/'));
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({models,summary},null,2),{flag:'wx'});
