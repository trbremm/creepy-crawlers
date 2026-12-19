// Read the completed tapes. Select episodes without any positions or outcome labels.
import assert from 'node:assert/strict';
import {empty} from '../docs/kraken/nest.mjs';
import {span,end} from '../kraken/garden.mjs';
const sum=a=>a.reduce((x,y)=>x+y,0);
const norm=a=>Math.hypot(...a);
const distance=(a,b)=>norm(a.map((x,j)=>x-b[j]));
function relations(rows){
  const series=rows[0].up.map((_,i)=>rows.map(f=>f.nest[i][0][0]));
  const unit=series.map(a=>{
    const avg=sum(a)/a.length,x=a.map(v=>v-avg);
    return x.map(v=>v/(norm(x)||1));
  });
  return unit.flatMap((a,i)=>unit.slice(0,i).map(b=>sum(a.map((v,k)=>v*b[k]))));
}
function discover(fs){
  const changes=[],growth=[];
  let previous=null,last=0;
  for(let t=0;t<=fs.length-50;t+=25){
    const block=fs.slice(t,t+25),cur=relations(block);
    if(previous)changes.push({t,score:distance(cur,previous),before:previous,after:cur});
    previous=cur;
    const a=block.at(-1),count=sum(a.births)+sum(a.losses);
    if(t>=125)growth.push({t,score:count-last});
    last=count;
  }
  const max=a=>a.sort((x,y)=>y.score-x.score)[0];
  return {change:max(changes),growth:max(growth)};
}
export function investigation({world,sea,reset,get,save,sample,restore,snapshot,digest,kind}){
  const fs=Array.from({length:10},(_,i)=>get('film'+(span*i))).flat();
  const events=discover(fs);
  const adult=get('state'+end).body.lobes;
  function collect(n){
    return Array.from({length:n},()=>{
      const f=sample();
      return {motor:f.torque.flat(),tips:f.arms.flatMap(a=>a.at(-1)),up:f.up,center:f.center};
    });
  }
  function compare(a,b){
    const dx=a.map((r,t)=>distance(r.motor,b[t].motor));
    const tips=a.map((r,t)=>distance(r.tips,b[t].tips));
    const up=a.map((r,t)=>distance(r.up,b[t].up));
    return {first:dx.findIndex(v=>v>1e-10),peak:Math.max(...dx),tip:Math.max(...tips),up:Math.max(...up),
      motorTrace:dx.slice(0,8)};
  }
  function fork(t,modes,opts={}){
    const start=Math.floor(t/span)*span;
    restore(get('state'+start));
    for(let i=start;i<t;i++)sea.step();
    const saved=snapshot(),sums=sea.brain.lobes.map(l=>sum(l.tree.map(a=>a.stress)));
    const lo=sums.indexOf(Math.min(...sums)),hi=sums.indexOf(Math.max(...sums));
    function run(mode){
      restore(saved);
      const b=sea.brain,L=b.lobes;
      world.omit=mode==='omission'?t:null;
      world.dark=!!opts.dark;world.noSource=mode==='missingSource';
      if(mode==='exchange'){
        const field=L[0].field;
        delete L[0].field;
        [L[lo],L[hi]]=[L[hi],L[lo]];
        L[0].field=field;
      }else if(mode==='phase'){
        for(const a of L[hi].tree)[a.p,a.q]=[-a.q,a.p];
      }else if(mode==='early'){
        const old=get('state125').body.lobes;
        L.forEach((l,i)=>l.tree=old[i].tree);
      }else if(mode==='pulse'){
        L[hi].tree[0].p+=.3;
      }else if(mode==='prune'){
        L.forEach(l=>l.tree.forEach(a=>a.bud=null));
        b.cut.noGrowth=true;
      }else if(mode==='doubleCut'||mode==='doubleShift'){
        Object.assign(b.cut,{cutLocal:true,cutBulb:true,shiftSmell:mode==='doubleShift'});
      }else if(mode==='localOnly')b.cut.cutBulb=true;
      else if(mode==='centralOnly')b.cut.cutLocal=true;
      else if(mode==='localShift')Object.assign(b.cut,{cutBulb:true,shiftSmell:true});
      else if(mode==='centralShift')Object.assign(b.cut,{cutLocal:true,shiftSmell:true});
      else if(mode)b.cut[mode]=true;
      return collect(opts.n??40);
    }
    const original=run(null);
    if(!opts.dark)assert.deepEqual(original.map(x=>x.motor),fs.slice(t,t+original.length).map(x=>x.torque.flat()));
    const data={t,lo,hi};
    const trials=Object.fromEntries(modes.map(m=>[m,run(m)]));
    for(const [m,v] of Object.entries(trials))data[m]=compare(original,v);
    if(trials.doubleCut){
      for(const path of ['double','local','central']){
        data[path+'Address']=compare(trials[path+(path==='double'?'Cut':'Only')],trials[path+'Shift']);
      }
      assert.equal(data.doubleAddress.peak,0);
    }
    world.omit=null;world.dark=false;world.noSource=false;
    return data;
  }
  const results={events};
  results.growth=fork(events.growth.t,['prune','noNest','early','sham']);
  assert.equal(results.growth.sham.peak,0);
  results.change=fork(events.change.t,['noRing','exchange','phase','pulse','omission','noReturn']);
  results.dark=fork(1075,['shiftSmell','noSmell','missingSource','doubleCut','doubleShift',
    'localOnly','centralOnly','localShift','centralShift'],{dark:true,n:50});
  // Common tank, cloned naive internal and physical state. No new growth or weight updates in the trees.
  world.kind='common';
  function plant(mode){
    reset();
    const b=sea.brain;
    if(mode==='adult'){
      b.lobes=structuredClone(adult);
    }else{
      b.cut.noGrowth=true;b.cut.freezeNest=true;b.cut.keepBuds=true;
      b.lobes.forEach((l,i)=>{
        const tree=adult[mode==='reverse'?7-i:i].tree;
        l.tree=tree.map(v=>{
          const a=empty();
          if(mode!=='naive'&&mode!=='shape')a.w=v.w.slice();
          if(v.bud&&mode!=='naive'&&mode!=='weights')a.bud={p:0,w:mode==='shape'?0:v.bud.w,last:0};
          return a;
        });
      });
    }
    const rows=collect(75);
    if(mode==='adult')save('adult',rows);
    if(mode==='both')save('transplant',rows);
    return rows;
  }
  const naive=plant('naive'),both=plant('both');
  results.common={naive:digest(naive),combined:compare(naive,both),combinedHash:digest(both)};
  for(const mode of ['shape','weights','reverse','adult']){
    const test=plant(mode);
    results.common[mode]={againstNaive:compare(naive,test),againstBoth:compare(both,test)};
  }
  save('forks',results);
  console.log(kind,events.change.t,events.growth.t,results.dark.shiftSmell.peak,results.common.combined.tip);
}
