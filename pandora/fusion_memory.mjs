import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {leaf,fuse,develop} from '../volumes/fusion_memory.mjs';
const {board,seed,resume,arm='local',suite='full',protectedHistory=false}=JSON.parse(readFileSync(0,'utf8'));
const build=(s,options)=>develop(board,s,{arm,...options});
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const labels=o=>board.stages[Math.log2(o.size)].boundary;
const clock=o=>({1:32,2:38,4:59})[o.size];
const silent={freeze:true};
function wait(b,t,m=silent){for(let i=0;i<t;i++)b.step({},m);}
// Only the examiner knows the environmental convention. Both twins receive
// the same first contacts and opposite later touches, balanced on exam.
function target(o,k,world){
  const index=labels(o).indexOf(k);
  const flip=((seed>>1)+o.id.charCodeAt(0)+o.size)%2;
  const pattern={1:[1,-1],2:[-1,1,1,-1],4:[1,1,-1,1,-1,-1,1,-1]}[o.size];
  return world*(flip?1:-1)*pattern[index];
}
function episode(b,o,k,lag,mode){
  let r=b.step({hits:[[o.start,k]]},mode);
  for(let i=1;i<lag;i++)r=b.step({},mode);
  return r;
}
function practice(state,world,reps=3,policy='mixed',mode={}){
  if(protectedHistory&&state.ids.length>1)mode={...mode,protect:true};
  const b=build(state),index=state.organs.length-1,o=state.organs[index],keys=labels(o);
  let x=seed*79+o.id.charCodeAt(0)*31+o.size;
  const order=[];
  for(let i=0;i<reps;i++){
    const list=keys.slice();
    if(policy==='mixed')list.push(...keys.slice(0,-1),...keys.slice(0,-1));
    if(policy==='rare')list.fill(keys.at(-1));
    while(list.length){
      x=(Math.imul(x,1664525)+1013904223)>>>0;
      order.push(list.splice(x%list.length,1)[0]);
    }
  }
  for(const k of order){
    wait(b,72,mode);
    episode(b,o,k,clock(o),mode);
    b.step({touch:[index,target(o,k,world)]},mode);
  }
  return b.save();
}
function clear(state){
  const b=build(state);wait(b,72);return b.save();
}
function summary(rows){
  const good=rows.filter(x=>x.correct);
  return {hits:good.length,total:rows.length,rare:good.filter(x=>x.rare).length,
    directed:rows.filter(x=>x.directed).length,answers:rows.map(x=>x.sign)};
}
function test(state,world=1,{cut=0,shift=0,indices,swap=false}={}){
  const rows=[];
  state.organs.forEach((o,i)=>{
    if(indices&&!indices.includes(i))return;
    for(const k of labels(o)){
      const b=build(state,{cut});
      const {taps,forecast}=episode(b,o,swap?(k+4)%8:k,clock(o)+shift,silent).readings[i];
      const sign=Math.abs(forecast)>.01?Math.sign(forecast):0;
      const directed=taps[k]-Math.max(...labels(o).filter(x=>x!==k).map(x=>taps[x]))>.001;
      rows.push({correct:sign===target(o,k,world),sign,directed,rare:k===labels(o).at(-1)});
    }
  });
  return summary(rows);
}
function temporalTest(state,mode={}){
  const b=build(state);
  let loss=0,power=0;
  const per=state.ids.map(()=>[0,0]);
  for(let t=0;t<120;t++){
    const hits=t%5?[]:state.ids.map((_,j)=>[j,(j+t/5)%2*4]);
    for(const [j,h] of b.step({hits},{freeze:true,...mode}).history.entries()){
      for(const x of h.residual)per[j][0]+=x*x;
      for(const x of h.input)per[j][1]+=x*x;
      for(const x of h.residual)loss+=x*x;
      for(const x of h.input)power+=x*x;
    }
  }
  assert(Number.isFinite(loss/power));
  return {total:loss/power,per:per.map(([e,p])=>e/p)};
}
function arrivals(state,gap){
  const results=[];
  for(const [a,d] of [[0,2],[1,1],[0,4],[7,3],[2,5],[6,0],[4,7],[3,6]]){
    const trial=build(state);
    let ok=true;
    for(let i=0;i<59+gap;i++){
      const hits=[];
      if(i===0)hits.push([0,a]);
      if(i===gap)hits.push([0,d]);
      const taps=trial.step({hits},silent).readings.at(-1).taps;
      if(!gap&&i===58){
        const keys=Array.from(new Set([a,d]));
        ok=Math.min(...keys.map(k=>taps[k]))-Math.max(...taps.filter((_,k)=>!keys.includes(k)))>.001;
      }
      for(const [t,k] of [[58,a],[58+gap,d]])if(gap&&i===t)
        ok&&=taps[k]-Math.max(...taps.filter((_,j)=>j!==k))>.001;
    }
    results.push(+ok);
  }
  return results;
}
function audit(state,donor){
  const s=clear(state),last=s.organs.length-1,old=Array.from({length:last},(_,i)=>i);
  const swapped=structuredClone(s),blank=structuredClone(s);
  s.organs.forEach((o,i)=>{
    swapped.organs[i].cells=structuredClone(donor.organs[i].cells);
    blank.organs[i].cells.forEach(c=>{c.w=0;c.on=false;});
  });
  const intact=test(s),opposite=test(swapped,-1);
  const report={intact,opposite,blank:test(blank),parents:test(s,1,{indices:old}),
    newPort:test(s,1,{indices:[last]}),address:test(s,1,{swap:true}),
    cuts:[1,2,3].map(cut=>test(s,1,{indices:[last],cut})),
    jitter:[-1,1].map(shift=>[test(s,1,{shift}),test(swapped,-1,{shift})]),
    temporal:[temporalTest(s),temporalTest(s,{disconnect:true})],
    active:s.sheets.map(l=>l.sheet.cells.reduce((n,c)=>n+c.active.length,0)),
    history:digest(s)};
  if(suite==='full'){
    report.gaps=Object.fromEntries([0,1,6,12,24,48,72,96].map(t=>[t,arrivals(s,t)]));
    report.regulation={};
    for(const t of [0,12,24,48,72,192]){
      const b=build(state);wait(b,t);
      report.regulation[t]=test(b.save());
    }
    for(const policy of ['uniform','rare','lock','frozen','passive']){
      const b=build(state);
      const m={lock:policy==='lock',freeze:policy==='frozen',freezeLoad:policy==='frozen'};
      if(policy==='passive'||policy==='frozen')wait(b,8*(72+59+1),m);
      const r=policy==='passive'||policy==='frozen'?b.save():
        practice(state,1,1,policy,m);
      const settled=clear(r);
      report.regulation[policy]={test:test(settled),error:temporalTest(settled),
        links:settled.sheets.map(l=>l.sheet.cells.reduce((n,c)=>n+c.active.length,0))};
    }
  }
  return report;
}
function raise(world){
  const children=['A','B','C','D'].map(id=>practice(leaf(id),world));
  const pairs=[0,2].map(j=>practice(fuse(children[j],children[j+1]),world));
  const joined=fuse(...pairs);
  const state=practice(joined,world);
  return {state,prior:[...children,...pairs].map(s=>test(clear(s),world)),
    traces:children.map(s=>digest(s.sheets[0].sheet.cells)),
    before:children.map(s=>temporalTest(clear(s)).total),
    unchanged:children.map((s,i)=>digest(s.sheets[0].sheet.cells)===digest(state.sheets[i].sheet.cells)),
    naive:test(clear(joined),world,{indices:[6]})};
}
if(resume){
  console.log(JSON.stringify(audit(resume.state,resume.donor)));
}else{
  const a=raise(1),d=raise(-1);
  assert.deepEqual(a.state.sensor,d.state.sensor);
  assert.deepEqual(a.state.sheets,d.state.sheets);
  const report=audit(a.state,d.state);
  console.log(JSON.stringify({prior:a.prior,naive:a.naive,report,before:a.before,unchanged:a.unchanged,
    resume:{state:a.state,donor:d.state}}));
}
