// node volumes/chromosomes.cjs select NEW.json
// node volumes/chromosomes.cjs check FROZEN.json NEW.json
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {random}=require('./genome_foragers.cjs');
const {moves,scenes,run}=require('./sex_predator.cjs');
const panel=require('./results/sex_predator_redraw.json').lines;
const seq=n=>Array.from({length:n},(_,i)=>i),ids=seq(16),full=65535;
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const pick=(r,a)=>a[Math.floor(r()*a.length)];
function shuffle(r,list){
  const a=list.slice();
  for(let i=a.length-1;i>0;i--){
    const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]];
  }
  return a;
}
function encode(g){
  return g.flatMap(({net,hunt,gain,heads})=>[net.bud,net.copy,net.dock,net.fire,
    hunt,gain,heads.map(h=>h.tick),heads.map(h=>h.angle)]);
}
function masks(map){
  assert.deepEqual(map.flat().slice().sort((a,b)=>a-b),ids);
  assert(map.every(c=>c.length));
  const result=[];
  for(const [i,c] of map.entries())for(let j=1;j<c.length;j++){
    for(let o=0;o<1<<map.length;o++){
      let m=0;
      map.forEach((chrom,k)=>chrom.forEach((x,t)=>{
        if(((o>>k)&1)^Number(i===k&&t>=j))m|=1<<x;
      }));
      assert(m!==0&&m!==full);
      result.push(m);
    }
  }
  assert.equal(result.length,(16-map.length)*2**map.length);
  return result;
}
function mismatch(map,a,b){
  const c=map.find(c=>c.includes(a));
  return c.includes(b)?Math.abs(c.indexOf(a)-c.indexOf(b))/(16-map.length):.5;
}
function mutate(map,r){
  const z=map.map(c=>c.slice()),op=r(),i=pick(r,seq(z.length)),c=z[i];
  if(op<.18&&z.length<3&&c.length>1){
    const j=1+Math.floor(r()*(c.length-1));z.splice(i+1,0,c.splice(j));
  } else if(op<.34&&z.length>1){
    const j=pick(r,seq(z.length).filter(t=>t!==i));
    c.push(...z[j]);z.splice(j,1);
  } else if(op<.6&&c.length>1){
    const a=pick(r,seq(c.length-1)),n=2+Math.floor(r()*(c.length-a-1));
    c.splice(a,n,...c.slice(a,a+n).reverse());
  } else {
    const [x]=c.splice(pick(r,seq(c.length)),1);
    const dest=pick(r,z);
    dest.splice(Math.floor(r()*(dest.length+1)),0,x);
  }
  return z.filter(c=>c.length);
}
function family(left,right,ws){
  const parents=[left,right].map(p=>encode(p.g));
  const labels=parents.map(p=>p.map(x=>JSON.stringify(x)));
  const diff=ids.filter(i=>labels[0][i]!==labels[1][i]);
  const bits=diff.reduce((m,i)=>m|1<<i,0);
  const nets=[new Map(),new Map()],cache=new Map();
  function decode(m){
    const get=i=>parents[(m>>i)&1][i];
    return [0,1].map(k=>{
      const s=k*8,key=(m>>s)&15;
      if(!nets[k].has(key))nets[k].set(key,{bud:get(s),copy:get(s+1),dock:get(s+2),fire:get(s+3)});
      return {net:nets[k].get(key),hunt:get(s+4),gain:get(s+5),
        heads:get(s+6).map((tick,j)=>({tick,angle:get(s+7)[j]}))};
    });
  }
  assert.deepEqual(decode(0),left.g);assert.deepEqual(decode(full),right.g);
  function score(m){
    m&=bits;
    if(cache.has(m))return cache.get(m);
    const g=decode(m),a=moves(g);
    let safe=0,food=0,alive=0,fed=0;
    for(const w of ws){
      safe+=run(a,w,true).n;
      const t=run(a,w);
      food+=t.n;alive+=t.alive;fed+=Number(t.alive&&t.n>0);
    }
    const result={safe,food,alive,fed,fitness:safe+food+4*alive,
      both:Number(g[0].hunt!==g[1].hunt)};
    cache.set(m,result);return result;
  }
  function distance(m){
    const allele=i=>labels[(m>>i)&1][i];
    return Math.min(...labels.flatMap(p=>[0,8].map(s=>ids.filter(i=>allele(i)!==p[i^s]).length)));
  }
  const name=[left,right].map(p=>p.id+'-'+p.start).join('/');
  return {name,diff,score,distance,decode,opposite:left.g[0].hunt!==right.g[0].hunt};
}
function families(sex,ws){
  const ps=panel.filter(l=>l.independent&&l.sex===sex);
  assert.equal(ps.length,6);
  return ps.flatMap((l,i)=>ps.slice(i+1).map(q=>family(l,q,ws)));
}
function select(seed,pairs){
  const r=random(seed);
  function grade(map){
    const ms=masks(map);
    const fitness=mean(pairs.map(p=>mean(ms.map(m=>p.score(m).fitness))));
    return {map,fitness};
  }
  const initial=grade([shuffle(r,ids)]);
  let elite=[initial];
  const history=[];
  for(let gen=1;gen<=28;gen++){
    const pool=elite.slice();
    for(let i=0;i<18;i++)pool.push(grade(mutate(pick(r,elite).map,r)));
    elite=[...new Map(pool.map(p=>[JSON.stringify(p.map),p])).values()]
      .sort((a,b)=>b.fitness-a.fitness).slice(0,5);
    history.push(elite[0]);
  }
  console.log(seed,initial.fitness,elite[0]);
  return {seed,initial,history,best:elite[0]};
}
const save=(path,o)=>fs.writeFileSync(path,JSON.stringify(o)+'\n',{flag:'wx'});
if(process.argv[2]==='select'){
  const pairs=families(true,scenes(930001,4,false));
  save(process.argv[3],[11,29,47].map(seed=>select(seed,pairs)));
}
const bit=(m,i)=>(m>>i)&1;
const entropy=p=>p===0||p===1?0:-p*Math.log2(p)-(1-p)*Math.log2(1-p);
const close=(a,b)=>assert(Math.abs(a-b)<1e-9,a+' != '+b);
function info(ms,map,pairs){
  const within=[],across=[],mi={},mismatchRates={};
  for(const a of ids)for(const b of ids.slice(a+1)){
    const p=mean(ms.map(m=>Number(bit(m,a)!==bit(m,b))));
    if(map)close(p,mismatch(map,a,b));
    mi[a+'-'+b]=1-entropy(p);mismatchRates[a+'-'+b]=p;
  }
  for(const pair of pairs){
    const w=[],x=[];
    for(const a of pair.diff)for(const b of pair.diff)if(b>a)
      (a>>3===b>>3?w:x).push(mi[a+'-'+b]);
    if(w.length)within.push(mean(w));
    if(x.length)across.push(mean(x));
  }
  return {within:mean(within),across:mean(across),loss:mismatchRates['4-12'],
    receptorMI:mi['4-12'],gainMI:mi['5-13'],mi,mismatchRates};
}
const keys=['safe','food','alive','fed','fitness','both','distance','copy'];
function average(rows){
  if(!rows.length)return null;
  return Object.fromEntries(keys.map(k=>[k,mean(rows.map(x=>x[k]))]));
}
function measure(pair,m,n){
  const a=pair.score(m),distance=pair.distance(m);
  return {...a,safe:a.safe/n,food:a.food/n,alive:a.alive/n,fed:a.fed/n,
    fitness:a.fitness/n,distance,copy:Number(distance===0)};
}
function evaluate(pairs,n,ms,map){
  const theory=info(ms,map,pairs);
  const families=pairs.map(p=>{
    const rows=ms.map(m=>measure(p,m,n)),all=average(rows);
    close(all.both,p.opposite?1-theory.loss:1);
    return {pair:p.name,opposite:p.opposite,all,
      mixed:average(rows.filter(a=>!a.copy)),dual:average(rows.filter(a=>!a.copy&&a.both))};
  });
  return {map,theory,families,all:average(families.map(f=>f.all)),
    aligned:average(families.filter(f=>!f.opposite).map(f=>f.all)),
    opposite:average(families.filter(f=>f.opposite).map(f=>f.all))};
}
function conditional(pairs,n,ms,r,keepGain=false){
  const real=[],nulls=[];
  let discarded=0;
  for(const p of pairs){
    const sites=p.diff.filter(i=>i%8!==4&&(!keepGain||i%8!==5));
    const count=m=>sites.filter(i=>bit(m,i)).length;
    for(const m of ms){
      if(m>full-m)continue;
      for(let rep=0;rep<4;rep++){
        let alt=m;
        const perm=shuffle(r,sites);
        sites.forEach((s,i)=>{alt=(alt&~(1<<s))|(bit(m,perm[i])<<s)});
        assert.equal(count(m),count(alt));
        for(const [a,b] of [[m,alt],[full-m,full-alt]]){
          const u=measure(p,a,n),v=measure(p,b,n);
          assert.equal(u.both,v.both);
          if(!u.both||u.copy||v.copy||u.distance!==v.distance){discarded++;continue}
          real.push(u);nulls.push(v);
        }
      }
    }
  }
  return {kept:real.length,discarded,real:average(real),scramble:average(nulls)};
}
function swapGain(map){
  return map.map(c=>c.map(x=>x%8===0?x+5:x%8===5?x-5:x));
}
function remap(map,order){
  let j=0;return map.map(c=>c.map(()=>order[j++]));
}
function check(frozen){
  const ws=scenes(930099,16,true),ps=families(false,ws),n=ws.length;
  const assess=map=>evaluate(ps,n,masks(map),map);
  const controls={parents:evaluate(ps,n,[0,full],null),
    whole:evaluate(ps,n,[255,65280],null),grouped:assess([ids])};
  const results=frozen.map(({seed,initial,best})=>{
    const r=random(930000+seed),map=best.map,order=map.flat();
    const evolved=assess(map),start=assess(initial.map);
    const randomMaps=seq(6).map(()=>assess(remap(map,shuffle(r,ids))));
    const shuffled=average(randomMaps.map(q=>q.all));
    const joined=assess([order]),split=assess([order.slice(0,8),order.slice(8)]);
    const displaced=assess(swapGain(map)),matched=conditional(ps,n,masks(map),r);
    console.log(seed,'within/across/loss',evolved.theory.within,evolved.theory.across,evolved.theory.loss);
    console.table({evolved:evolved.all,start:start.all,shuffled,split:split.all,
      displaced:displaced.all,real:matched.real,null:matched.scramble});
    return {seed,evolved,start,joined,split,displaced,matched,randomMaps,shuffled};
  });
  console.table(Object.fromEntries(Object.entries(controls).map(([k,v])=>[k,v.all])));
  return {controls,results};
}
if(process.argv[2]==='check'){
  const frozen=JSON.parse(fs.readFileSync(process.argv[3]));
  save(process.argv[4],check(frozen));
}
if(process.argv[2]==='cluster'){
  const ws=scenes(930099,16,true),ps=families(false,ws);
  const frozen=JSON.parse(fs.readFileSync(process.argv[3]));
  const results=frozen.map(({seed,best})=>{
    const m=masks(best.map);
    const outcome=conditional(ps,ws.length,m,random(930600+seed),true);
    console.log(seed,outcome);
    return {seed,...outcome};
  });
  save(process.argv[4],results);
}
if(process.argv[2]==='watch'){
  const ws=scenes(930099,16,true),p=families(false,ws)[0];
  const row=JSON.parse(fs.readFileSync(process.argv[3])).find(l=>l.seed===47);
  const order=row.best.map[0],j=order.indexOf(12);
  for(const cut of [j,j+1,j+2]){
    const m=order.slice(0,cut).reduce((a,i)=>a|(1<<i),0);
    for(const child of [m,full-m]){
      console.log(p.name,cut,p.decode(child).map(b=>b.hunt?'danger':'food'),p.score(child));
    }
  }
}
