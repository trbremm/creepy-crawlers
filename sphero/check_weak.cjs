'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'),K=require('../docs/frankenbolt/listening.js');
const frames=JSON.parse(require('node:zlib').gunzipSync(fs.readFileSync(__dirname+'/results/weak_frames.json.gz')));
const line=new K.Listener();
for(const [name,w] of Object.entries(K.words)){
  const samples=[0,4,1,2].map(i=>K.example(w).filter((_,j)=>j!==i));
  const models=K.assemble(samples);
  assert.equal(models.length,1);
  assert(line.teach(name,models[0]));
}
const ms=s=>s*1000;
function inspect(times,p){
  const hard=ear.pulses(times,p).map(ms),mask=line.probe(hard,times.map(ms));
  const low=ear.pulses(times,p,.2).map(ms);
  const shifted=mask.map((q,i)=>mask[(i+Math.floor(mask.length/2))%mask.length]);
  return {hard,base:line.hear(hard).answer,lower:line.hear(low).answer,
    guided:K.strongest(mask,p),global:K.strongest(mask,p,'global'),shift:K.strongest(shifted,p)};
}
function evaluate(f){
  const a=inspect(f.times,f.p),b=inspect(f.times,f.blank);
  const taps=f.taps.map(ms);
  const cues=taps.filter((_,i)=>i!==f.loss&&i!==f.target);
  const index=t=>taps.findLastIndex((x,i)=>i!==f.loss&&x<=t&&t-x<=180);
  const clean=a.hard.length===3&&a.hard.every((t,i)=>t===b.hard[i]&&t>=cues[i]&&t-cues[i]<=180&&taps[index(t)]===cues[i])&&b.hard.length===3;
  const hit=q=>q&&index(q.t)===f.target;
  return {a,b,clean,hit,f};
}
const cases=frames.map(evaluate);
const take=(q,thr)=>q?.score>thr?q.answer:null;
function totals(rows,mode,thr=.2){
  let right=0,wrong=0,blank=0,added=0,bad=0,falseAdd=0,paired=0,localized=0,ghost=0,off=0,disappears=0;
  for(const {a,b,f,clean,hit} of rows){
    const read=x=>mode==='lower'?x.lower:mode==='base'?x.base:x.base||take(x[mode],thr);
    const y=read(a),z=read(b);
    if(y===f.name)right++;
    else if(y)wrong++;
    if(z)blank++;
    if(!a.base&&y)y===f.name?added++:bad++;
    if(!b.base&&z)falseAdd++;
    if(clean&&['global','guided'].includes(mode)){
      paired++;
      if(z)ghost++;
      if(y&&hit(a[mode])&&y===f.name){
        localized++;
        const k=f.times.findIndex(t=>ms(t)===a[mode].t);
        assert(k>=0);
        if(f.blank[k]<=thr&&!z)disappears++;
      }
      else if(y)off++;
    }
  }
  const subset=['global','guided'].includes(mode)?{paired,localized,disappears,off,ghost}:{};
  return {n:rows.length,right,wrong,silent:rows.length-right-wrong,blank,added,bad,falseAdd,...subset};
}
const report={};
for(const d of [.25,1]){
  const rows=cases.filter(x=>x.f.d===d);
  const out=report[d]={};
  for(const m of ['base','lower','global','guided','shift'])out[m]=totals(rows,m);
  out.byBatch=[13217,14629,15803].map(b=>totals(rows.filter(x=>x.f.batch===b),'guided'));
  // Descriptive operating points only. Equal extra blank commands for both.
  const budget=Math.min(out.global.falseAdd,out.guided.falseAdd);
  for(const m of ['global','guided']){
    const scores=rows.map(x=>x.b[m]).filter(q=>q?.answer).map(q=>q.score).sort((a,b)=>b-a);
    const thr=out[m].falseAdd===budget ? .2 : (scores[budget]??0);
    out[m+'Matched']={thr,...totals(rows,m,thr)};
    assert.equal(out[m+'Matched'].falseAdd,budget);
  }
  console.table(out);
  console.table(out.byBatch);
}
const examples={};
for(const {a,b,clean,hit,f} of cases){
  if(!clean||!take(a.guided,.2))continue;
  const key=take(b.guided,.2)?'ghost':hit(a.guided)&&a.guided.answer===f.name?
    take(a.global,.2)?'hit':'selective':'miss';
  examples[key]??={seed:f.seed,d:f.d,loss:f.loss,target:f.target,name:f.name,taps:f.taps,a,b};
}
console.log(JSON.stringify(examples));
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({report,examples},null,2));
