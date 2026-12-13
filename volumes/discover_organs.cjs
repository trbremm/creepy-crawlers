// node volumes/discover_organs.cjs fit NEW.json
// node volumes/discover_organs.cjs test FROZEN.json NEW.json
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {random,worlds}=require('./genome_foragers.cjs');
const {develop,signal,fields,T,quantize,vary}=require('./genome_colonies.cjs');
const seeds=[11,29,47],size=48,generations=60;
const cues=Array.from({length:9},(_,i)=>[i%3-1,Math.floor(i/3)-1]);
const cache=new WeakMap();
function tissue(g){
  if(!cache.has(g)){
    const net=develop(g);
    cache.set(g,cues.map(c=>signal(net,c,{points:fields,amp:[1,1]}).map(quantize)));
  }
  return cache.get(g);
}
function responses(g){
  return g.heads.map(({tick},i)=>tissue(g.nets[i]??g.nets[0]).map(z=>z[tick]));
}
function actions(g,cut=-1){
  const outputs=responses(g);
  return cues.map((_,j)=>{
    let x=0,y=0;
    g.heads.forEach(({angle},i)=>{
      const v=i===cut?0:outputs[i][j];
      x+=v*Math.cos(angle);y+=v*Math.sin(angle);
    });
    const length=Math.hypot(x,y);
    return length<1e-9?[0,0]:[.42*x/length,.42*y/length];
  });
}
function episode(moves,w,trace){
  let x=0,y=0,n=0,[fx,fy]=w[0];
  const bin=d=>d>.012?1:d<-.012?-1:0;
  for(let t=0;t<80;t++){
    const dx=fx-x,dy=fy-y;
    const scent=(a,b)=>1/(1+.045*((dx-a)**2+(dy-b)**2));
    const j=4+bin(scent(.55,0)-scent(-.55,0))+3*bin(scent(0,.55)-scent(0,-.55));
    const [u,v]=moves[j];
    x+=u;y+=v;
    const ate=(fx-x)**2+(fy-y)**2<.8**2;
    if(ate){
      const [a,b]=w[++n];fx=x+a;fy=y+b;
    }
    if(trace)trace.push({t,x,y,cue:cues[j],u,v,ate});
  }
  return n;
}
const sum=a=>a.reduce((s,n)=>s+n,0);
function fit(seed,allow){
  const r=random(seed),ws=worlds(890001,24);
  const pick=a=>a[Math.floor(r()*a.length)];
  const tick=()=>1+Math.floor(r()*(T-1));
  function mutate(parent){
    if(!parent)return {nets:[vary(r)],heads:[0,1].map(()=>({tick:tick(),angle:r()*2*Math.PI}))};
    const nets=parent.nets.slice(),heads=parent.heads.map(h=>({...h}));
    const op=r();
    if(op<.1&&nets.length===1){
      // A copy initially changes no reply. The shared control retains one locus.
      if(allow)nets.push(nets[0]);
    } else if(op<.72){
      const i=Math.floor(r()*nets.length);
      nets[i]=vary(r,nets[i]);
    } else {
      const h=pick(heads);
      if(r()<.4)h.tick=tick();
      else h.angle+=(r()-.5)*(r()<.25?2*Math.PI:1.2);
    }
    return {nets,heads};
  }
  let elite=[],founder;
  const history=[];
  for(let gen=0;gen<generations;gen++){
    const batch=Array.from({length:size},()=>{
      const parent=gen?pick(elite):null,g=mutate(parent?.g);
      const m=actions(g);
      const food=sum(ws.map(w=>episode(m,w)));
      const copy=g.nets.length===2&&!parent.copy?{gen,before:parent.g,food}:parent?.copy;
      if(copy?.gen===gen)assert.equal(food,parent.food);
      return {g,food,copy,gen,parent};
    });
    // Fresh tie breakers let exact duplicates survive without a copy bonus.
    elite=[...elite,...batch].map(p=>({...p,tie:r()}))
      .sort((a,b)=>b.food-a.food||b.tie-a.tie).slice(0,8);
    if(!gen)founder=elite[0].g;
    history.push(elite[0].food);
  }
  const {g,food,copy}=elite[0],ancestry=[];
  for(let p=elite[0];p;p=p.parent){
    const changed=p.g.nets.map((n,i)=>n!==p.parent?.g.nets[i]);
    ancestry.unshift({gen:p.gen,food:p.food,changed,heads:p.g.heads});
  }
  return {seed,allow,g,food,founder,copy,history,ancestry};
}
const save=(path,obj)=>fs.writeFileSync(path,JSON.stringify(obj)+'\n',{flag:'wx'});
module.exports={tissue,cues,episode,actions};
if(require.main===module&&process.argv[2]==='fit'){
  const lines=seeds.flatMap(seed=>[true,false].map(allow=>{
    const l=fit(seed,allow);
    console.log({seed,allow,founder:l.history[0],copy:l.copy?.gen,atCopy:l.copy?.food,food:l.food});
    return l;
  }));
  save(process.argv[3],{seeds,size,generations,lines});
}

function test(line,single,ws){
  const {g,founder,copy,seed}=line;
  assert.deepEqual(founder,single.founder);
  const a=g.nets[0],b=g.nets[1]??a,old=copy?.before.nets[0]??a;
  const cases={intact:g,founder,single:single.g,mute0:g,mute1:g};
  if(copy)Object.assign(cases,{ancestor:copy.before,share0:{...g,nets:[a]},
    share1:{...g,nets:[b]},oldBoth:{...g,nets:[old]},
    old0:{...g,nets:[old,b]},old1:{...g,nets:[a,old]}});
  const scores={},moves={},summary={};
  for(const [name,genome] of Object.entries(cases)){
    const m=moves[name]=actions(genome,name.startsWith('mute')?Number(name.at(-1)):-1);
    const counts=scores[name]=ws.map(w=>episode(m,w));
    const diff=counts.map((n,i)=>scores.intact[i]-n);
    summary[name]={food:sum(counts),wins:diff.filter(d=>d>0).length,
      losses:diff.filter(d=>d<0).length,changed:m.filter((v,j)=>!sameMove(v,moves.intact[j])).length};
  }
  const replies=responses(g);
  // All nonzero tap times, allowing a motor reversal for sign.
  const retap=[a,b].map(net=>replies.map(out=>{
    const matches=[];
    for(let i=1;i<T;i++)for(const sign of [-1,1]){
      if(tissue(net).every((z,j)=>sign*z[i]===out[j]))matches.push(sign*i);
    }
    return matches;
  }));
  console.log(seed,{replies,retap:JSON.stringify(retap)});
  console.table(summary);
  return {seed,summary,scores,replies,retap,moves};
}
function sameMove(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1])<1e-10}
if(require.main===module&&['test','watch'].includes(process.argv[2])){
  const freeze=JSON.parse(fs.readFileSync(process.argv[3]));
  const ws=worlds(890099,128,true);
  const results=seeds.map(seed=>{
    const [line,single]=freeze.lines.filter(l=>l.seed===seed);
    assert(line.allow&&!single.allow);
    return test(line,single,ws);
  });
  if(process.argv[2]==='test')save(process.argv[4],{seed:890099,cues,results});
  else {
    const [s,w,mode]=process.argv.slice(4),{moves}=results.find(row=>row.seed===Number(s));
    const base=[],other=[];
    episode(moves.intact,ws[w],base);episode(moves[mode],ws[w],other);
    console.log(base.flatMap((step,t)=>sameMove([step.x,step.y],[other[t].x,other[t].y])?
      []:[{intact:step,alternative:other[t]}])[0]??'Identical path');
  }
}
