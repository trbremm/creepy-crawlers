// node volumes/sex_predator.cjs fit NEW.json
// node volumes/sex_predator.cjs test FROZEN.json NEW.json
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {random,worlds}=require('./genome_foragers.cjs');
const {T,vary}=require('./genome_colonies.cjs');
const {tissue,cues,actions,episode}=require('./discover_organs.cjs');
const founders=[11,29],starts=[1,2,3],rounds=36,births=32;
const precursor=id=>require('./results/discovery_freeze.json').lines.find(l=>l.seed===id&&l.allow).copy.before;
function founder(id){
  const g=precursor(id);
  return [{net:g.nets[0],heads:g.heads,gain:1,hunt:false},null];
}
function scenes(seed,n,reflect){
  const r=random(seed+1000);
  return worlds(seed,n).flatMap(w=>{
    const a=2*Math.PI*r(),d=3+3*r(),px=d*Math.cos(a),py=d*Math.sin(a);
    const list=[{w,px,py}];
    if(reflect)list.push({w:w.map(([x,y])=>[x,-y]),px,py:-py});
    return list;
  });
}
// Local concentration differences only. A steeper field makes hunter odor short range.
function smell(x,y,k,threshold,key){
  const bin=d=>d>threshold?1:d< -threshold?-1:0;
  const c=(a,b)=>1/(1+k*((x-a)**2+(y-b)**2));
  const samples=[c(.55,0),c(-.55,0),c(0,.55),c(0,-.55)];
  if(key){
    const d=key.material.sites(key,samples,()=>[[.55,0],[-.55,0],[0,.55],[0,-.55]].map(([x,y])=>({x,y,z:0})));
    for(let i=0;i<4;i++) samples[i]*=1-d[i];
  }
  return 4+bin(samples[0]-samples[1])+3*bin(samples[2]-samples[3]);
}
function moves(g,mode='live'){
  const sums=[false,true].map(()=>cues.map(()=>[0,0]));
  for(const [i,b] of g.entries()){
    if(!b||mode==='mute'+i)continue;
    const net=mode==='same1'?g[1].net:mode==='same0'?g[0].net:b.net??g[0].net;
    tissue(net).forEach((z,j)=>{
      const v=sums[Number(b.hunt)][j];
      for(const h of b.heads){
        v[0]+=b.gain*z[h.tick]*Math.cos(h.angle);
        v[1]+=b.gain*z[h.tick]*Math.sin(h.angle);
      }
    });
  }
  return sums[0].flatMap(([x,y])=>sums[1].map(([u,v])=>{
    const r=Math.hypot(x+u,y+v);
    return r<1e-9?[0,0]:[.42*(x+u)/r,.42*(y+v)/r];
  }));
}
function run(m,s,safe=false,mode='live',trace=null,foodThreshold=.012,material=null){
  const nose=material?[{material},{material}]:[];
  let x=0,y=0,n=0,[fx,fy]=s.w[0],{px,py}=s;
  for(let t=0;t<80;t++){
    const food=smell(fx-x,fy-y,.045,foodThreshold,nose[0]);
    const predator=safe||mode==='blind'?4:smell(px-x,py-y,.35,.10,nose[1]);
    const [u,v]=m[9*food+(mode==='reverse'?8-predator:predator)];
    // The pursuer moves toward the position at the start of this tick.
    if(!safe){
      const k=.32/Math.hypot(px-x,py-y);
      px+=(x-px)*k;py+=(y-py)*k;
    }
    x+=u;y+=v;
    const dead=!safe&&(x-px)**2+(y-py)**2<.68**2;
    const ate=!dead&&(x-fx)**2+(y-fy)**2<.8**2;
    if(ate){
      const [a,b]=s.w[++n];fx=x+a;fy=y+b;
    }
    if(trace)trace.push({t,x,y,px,py,food,predator,u,v,ate,dead});
    if(dead)return {n,alive:0};
  }
  return {n,alive:1};
}
function mutate(g,r,independent,rewire){
  const i=g[1]?Number(r()<.5):0,op=r(),b={...g[i]};
  if(!g[1]&&op<.25)return [g[0],{...g[0],net:independent?g[0].net:null}];
  if(op<.17){
    b.hunt=!b.hunt;
    // Alternative grammar only: either receptor change can redraw the signed coupling.
    if(rewire)b.gain=(rewire()<.5?-1:1)*2**(4*rewire()-2);
  }
  else if(op<.43){
    const j=independent?i:0;
    g[j]={...g[j],net:vary(r,g[j].net)};
    return g;
  } else if(op<.58)b.gain=Math.sign(b.gain)*Math.max(.1,Math.min(4,Math.abs(b.gain)+(r()-.5)*1.6));
  else {
    b.heads=b.heads.map(h=>({...h}));
    const h=b.heads[Math.floor(2*r())];
    if(op<.74)h.tick=1+Math.floor((T-1)*r());
    else h.angle+=(r()-.5)*(r()<.4?2*Math.PI:1.6);
  }
  g[i]=b;
  return g;
}
const safeTrain=scenes(920011,12,false),huntTrain=scenes(920012,24,false);
function fitness(g){
  const m=moves(g);
  let score=0;
  for(const w of safeTrain)score+=run(m,w,true).n;
  for(const w of huntTrain){const a=run(m,w);score+=a.n+4*a.alive}
  return score;
}
function fit(id,start,sex,independent,redraw){
  const seed=id*10000+start,r=random(seed),mut=random(seed+500);
  const rewire=redraw?random(seed+900):null;
  let serial=0,mixed=0;
  function individual(g,parents=[],junction=false){
    return {g,parents,junction,serial:serial++,score:fitness(g),alleles:g.map(x=>JSON.stringify(x))};
  }
  let elite=Array.from({length:8},()=>individual(founder(id)));
  const history=[];
  for(let gen=1;gen<=rounds;gen++){
    const pool=elite.slice();
    for(let k=0;k<births/2;k++){
      const i=Math.floor(r()*8),j=(i+1+Math.floor(r()*7))%8;
      const a=elite[i],b=elite[j];
      assert.notEqual(a.serial,b.serial);
      for(const [p,q] of [[a,b],[b,a]]){
        const parents=sex?[p,q]:[p];
        const child=[p.g[0],sex?q.g[1]:p.g[1]];
        // Both parents must differ on both sides for an unambiguous recombinant.
        const junction=sex&&p.alleles.every((v,n)=>v!==q.alleles[n]);
        if(junction)mixed++;
        pool.push(individual(mutate(child,mut,independent,rewire),parents,junction));
      }
    }
    elite=pool.map(p=>({...p,tie:r()})).sort((a,b)=>b.score-a.score||b.tie-a.tie).slice(0,8);
    history.push(elite[0].score);
  }
  const best=elite[0],seen=new Set(),crosses=[];
  function visit(p){
    if(seen.has(p.serial))return;
    seen.add(p.serial);
    if(p.junction)crosses.push(p.serial);
    p.parents.forEach(visit);
  }
  visit(best);
  // Follow each final locus through its actual source, excluding unrelated ancestors.
  const paths=best.g.map((b,i)=>{
    const rows=[];
    for(let p=best;p.parents.length;){
      const parent=p.parents[sex?i:0];
      rows.push([p.serial,parent.serial,p.junction,p.alleles[i]!==parent.alleles[i]]);
      if(!parent.g[i])break;
      p=parent;
    }
    return rows;
  });
  return {id,start,sex,independent,g:best.g,history,mixed,crosses,paths};
}
const save=(path,data)=>fs.writeFileSync(path,JSON.stringify(data)+'\n',{flag:'wx'});
if(require.main===module&&['fit','redraw'].includes(process.argv[2])){
  const redraw=process.argv[2]==='redraw';
  const lines=[];
  for(const id of founders)for(const start of starts)for(const sex of [true,false])for(const independent of [true,false]){
    const l=fit(id,start,sex,independent,redraw);
    console.log(id,start,sex,independent,l.history.at(-1),l.g.map(b=>b?.hunt),l.mixed);
    lines.push(l);
  }
  save(process.argv[3],{rounds,births,lines,...redraw?{redraw}:{}});
}
function totals(g,ws,safe=false,mode='live'){
  const m=moves(g,mode),rows=ws.map(w=>run(m,w,safe,mode));
  return {food:rows.reduce((n,a)=>n+a.n,0),alive:rows.filter(a=>a.alive).length,
    fed:rows.filter(a=>a.alive&&a.n).length};
}
if(require.main===module&&process.argv[2]==='probe'){
  for(const id of founders){
    const g=founder(id),a=g[0];
    const show=(label,p)=>console.log(id,label,fitness(p),totals(p,safeTrain,true).food,totals(p,huntTrain));
    show('founder',g);
    for(const hunt of [false,true])for(const sign of [1,-1]){
      const b={...a,hunt,gain:sign};
      show([hunt,sign],[a,b]);
    }
  }
}
if(require.main===module&&process.argv[2]==='gain'){
  for(const id of founders){
    const a=founder(id)[0];
    for(const hunt of [false,true])for(const gain of [.5,1,2,-.5,-1,-2]){
      const g=[a,{...a,hunt,gain}],trace=[],m=moves(g);
      for(const s of huntTrain)run(m,s,false,'live',trace);
      console.log(id,hunt,gain,fitness(g),totals(g,safeTrain,true).food,totals(g,huntTrain),
        'stalls',trace.filter(z=>!z.u&&!z.v).length,'of',trace.length);
    }
  }
}
function check(g,ws){
  const cases={};
  for(const mode of ['live','blind','reverse','mute0','mute1',...(g[1]?.net?['same0','same1']:[])]){
    const safe=totals(g,ws,true,mode),chase=totals(g,ws,false,mode);
    cases[mode]={safe:safe.food,...chase};
  }
  const m=moves(g);
  let turns=0,away=0;
  // Compare opposite hunter cues without moving the food.
  for(let f=0;f<9;f++)for(let p=0;p<4;p++){
    const [x,y]=m[9*f+p],[u,v]=m[9*f+8-p];
    if(Math.hypot(x-u,y-v)>1e-9)turns++;
    if((x-u)*cues[p][0]+(y-v)*cues[p][1]<-1e-9)away++;
  }
  return {turns,away,...cases};
}
const read=path=>JSON.parse(fs.readFileSync(path));
if(require.main===module&&process.argv[2]==='test'){
  const ws=scenes(920099,128,true);
  const base={};
  for(const id of founders){
    const g=founder(id),m=moves(g),old=actions(precursor(id));
    for(const s of ws)assert.equal(run(m,s,true).n,episode(old,s.w));
    base[id]=check(g,ws);
    assert.deepEqual(base[id].live,base[id].blind);
    console.log(id,base[id].live);
  }
  const results=[];
  for(const path of process.argv.slice(3,5)){
    const {lines,redraw=false}=read(path);
    assert.equal(lines.length,24);
    for(const l of lines){
      const {id,start,sex,independent,g,history}=l;
      assert.equal(fitness(g),history.at(-1));
      const test=check(g,ws),hunter=g.findIndex(b=>b?.hunt);
      if(hunter===-1)assert.deepEqual(test.live,test.blind);
      if(g.filter(b=>b?.hunt).length===1)assert.deepEqual(test.blind,test['mute'+hunter]);
      const retainedMix=l.paths.some(path=>path.some(([,,junction,changed])=>junction&&!changed));
      results.push({redraw,id,start,sex,independent,hunter,retainedMix,...test});
      if(redraw&&sex&&independent)console.log(id,start,hunter,JSON.stringify(test));
    }
  }
  save(process.argv[5],{seed:920099,base,results});
}
if(require.main===module&&process.argv[2]==='watch'){
  const [file,id,start,index]=process.argv.slice(3);
  const {g}=read(file).lines.find(l=>l.id===+id&&l.start===+start&&l.sex&&l.independent);
  const s=scenes(920099,128,true)[+index],m=moves(g),a=[],b=[];
  console.log(run(m,s,false,'live',a),run(m,s,false,'blind',b));
  const i=a.findIndex((z,t)=>Math.hypot(z.x-b[t]?.x,z.y-b[t]?.y)>1e-9);
  console.log({live:a[i],blind:b[i],lastBlind:b.at(-1).t,meals:a.filter(z=>z.ate).map(z=>z.t)});
}

module.exports={moves,run,scenes,founder};
