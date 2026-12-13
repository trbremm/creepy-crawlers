/* node volumes/genome_foragers.cjs [new-result.json]
   Distances in body units, angles in radians. A genome is six independent buds. */
'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {sin,cos,PI,tanh} = Math;
const N=6, T=80, speed=.42, mouth=.8;
function random(seed) {
  let s=seed;
  return () => ((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
}
const each=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const sum=a=>a.reduce((x,y)=>x+y,0);
const bounds={angle:PI, reach:[.5,3], bend:PI, extension:[.2,2],
  sprout:[2,18], spin:.15, bid:[.3,1.8], weight:1.6};
function genome(r, parent) {
  return each(N,i=>{
    const g={};
    for (const [k,b] of Object.entries(bounds)) {
      const [lo,hi]=Array.isArray(b)?b:[-b,b];
      if (!parent || r()<.012) g[k]=lo+(hi-lo)*r();
      else {
        const d=r()<.17 ? (r()+r()-1)*.19*(hi-lo) : 0;
        g[k]=Math.max(lo,Math.min(hi,parent[i][k]+d));
      }
    }
    return g;
  });
}
function worlds(seed,n,paired=false) {
  const r=random(seed), out=[];
  for(let i=0;i<n;i++) {
    // At least 4.5 units per food item, so 12 entries cover 80 ticks.
    const w=each(12,()=>{const a=2*PI*r(), d=4.5+3*r();return [d*cos(a),d*sin(a)]});
    assert(w.flat().every(Number.isFinite));
    out.push(w);
    if(paired) out.push(w.map(([x,y])=>[x,-y]));
  }
  return out;
}
function hatch(g) {
  return g.map(gene=>({g:gene,a:gene.angle,len:0,arm:0,e:1.4,v:0,claim:0}));
}
function sites(c) {
  const x=c.len*cos(c.a), y=c.len*sin(c.a);
  return [x,y,x+c.arm*cos(c.a+c.g.bend),y+c.arm*sin(c.a+c.g.bend)];
}
function scent(dx,dy) {return 12/(12+dx*dx+dy*dy)}
// Negative mode codes denote interventions. 0..5 keep one spatial arbor.
const LIVE=-1, CENTER=-2, MIRROR=-3, STILL=-4, TRUNK=-5;
function sense(c,i,x,y,mode) {
  if(mode===CENTER || (mode>=0 && mode!==i)) return scent(x,y);
  if(mode===MIRROR) y=-y;
  const dx=x-c.len*cos(c.a), dy=y-c.len*sin(c.a);
  const primary=scent(dx,dy);
  if(!c.arm || mode===TRUNK) return primary;
  const b=c.a+c.g.bend;
  return .5*(primary+scent(dx-c.arm*cos(b),dy-c.arm*sin(b)));
}
function turn(drive) {return .65*tanh(1.7*drive)}
function command(cells,x,y,mode) {
  let drive=0;
  for(let i=0;i<N;i++) if(cells[i].e>0)
    drive+=cells[i].g.weight*sense(cells[i],i,x,y,mode);
  return turn(drive);
}
function probe(cells,p,mode) {
  for(let k=1;k<=5;k++) {
    const x=6*cos(k*PI/6),y=6*sin(k*PI/6);
    const l=command(cells,x,y,mode),r=command(cells,x,-y,mode);
    p.n++; p.good+=Number(l-r>.001); p.both+=Number(l>0&&r<0); p.delta+=l-r;
  }
}
function live(g,world,mode=LIVE,stats=null,tape=null,trace=null) {
  const cells=hatch(g);
  let bank=26, meals=0, x=0,y=0,h=0,[fx,fy]=world[0];
  for(let t=0;t<T;t++) {
    const dx=fx-x,dy=fy-y;
    const u=dx*cos(h)+dy*sin(h),v=dy*cos(h)-dx*sin(h);
    let total=0,drive=0;
    for(let i=0;i<N;i++) {
      const c=cells[i];
      if(c.e<=0) continue;
      c.v=sense(c,i,u,v,mode);
      drive+=c.g.weight*c.v;
      c.claim=c.g.bid*(.1+c.v);
      total+=c.claim;
    }
    const steering=tape ? tape[t] : turn(drive);
    if(!Number.isFinite(steering+bank+fx+fy)) throw Error('Invalid simulation state');
    if(stats && (t===8||t===24||t===48)) probe(cells,stats,mode);
    if(trace) trace.push({t,x,y,h,fx,fy,meals,bank,steering,
      cells:cells.map(c=>c.e>0?{tips:sites(c),energy:c.e,activity:c.v,angle:c.a}:null)});
    // Scarce food-derived flux is shared in proportion to activity and affinity.
    const flux=total?Math.min(bank,.54):0;
    bank-=flux;
    for(const c of cells) {
      if(c.e<=0) continue;
      const a=c.g, d=a.spin*c.v;
      if(mode!==STILL) c.a+=d;
      c.e+=flux*c.claim/total-.067-.009*(c.len+c.arm)-.13*Math.abs(d);
      if(c.e>.2) {
        const grow=Math.min(.36,a.reach-c.len);
        c.len+=grow; c.e-=.045*grow;
        if(t>=a.sprout && c.e>.42) {
          if(stats && c.arm===0) stats.branches++;
          const add=Math.min(.27,a.extension-c.arm);
          c.arm+=add; c.e-=.065*add;
        }
      }
      if(stats && c.e<=0) stats.deaths++;
    }
    h+=steering; x+=speed*cos(h); y+=speed*sin(h);
    if((fx-x)**2+(fy-y)**2<=mouth**2) {
      meals++; bank+=5;
      fx=x+world[meals][0]; fy=y+world[meals][1];
    }
  }
  return meals;
}
function score(g,ws) {let s=0; for(const w of ws) s+=live(g,w);return s}
function rank(pop,ws) {
  return pop.map(p=>({...p,food:score(p.g,ws)})).sort((a,b)=>b.food-a.food);
}
function evolve(seed) {
  const r=random(seed), base=each(48,id=>({id,g:genome(r)}));
  let pop=base;
  const curve=[];
  for(let gen=0;gen<40;gen++) {
    const ranked=rank(pop,worlds(100000*seed+gen,12));
    curve.push([ranked[0].food,sum(ranked.map(p=>p.food))/48]);
    if(gen===39) {pop=ranked;break}
    pop=each(48,i=>{
      if(i<4) return ranked[i];
      const p=ranked[Math.floor(8*r())];
      return {id:p.id,g:genome(r,p.g)};
    });
  }
  const qualifier=worlds(200000*seed,48);
  const best=rank(pop.slice(0,8),qualifier)[0];
  const founder=rank(base,qualifier)[0], ancestor=base[best.id];
  let neutral=ancestor.g;
  for(let i=1;i<40;i++) neutral=genome(r,neutral);
  return {seed,curve,best,founder,ancestor,neutral};
}
function assess(g,ws,mode=LIVE) {
  const p={n:0,good:0,both:0,delta:0,branches:0,deaths:0};
  const meals=ws.map(w=>live(g,w,mode,p));
  return {food:sum(meals),meals,...p,meanContrast:p.delta/p.n};
}
function test(line,ws) {
  const g=line.best.g;
  const scores={};
  for(const key of ['ancestor','founder','best']) scores[key]=assess(line[key].g,ws);
  scores.neutral=assess(line.neutral,ws);
  for(const [name,mode] of Object.entries({center:CENTER,mirror:MIRROR,noRotation:STILL,trunk:TRUNK}))
    scores[name]=assess(g,ws,mode);
  const single=each(N,i=>assess(g,ws,i));
  const trace=[],replayed=[];
  for(let i=0;i<ws.length;i++) {
    const frames=[];
    live(g,ws[i],LIVE,null,null,frames);
    if(i===0) trace.push(...frames);
    replayed.push(live(g,ws[i^1],LIVE,null,frames.map(f=>f.steering)));
  }
  assert.equal(scores.center.delta,0);
  assert.equal(scores.best.n,ws.length*15);
  return {...line,scores,single,trace,oppositeReplay:sum(replayed)};
}
function report(l) {
  const s=l.scores;
  console.log('seed',l.seed,'food',Object.fromEntries(Object.entries(s).map(([k,v])=>[k,v.food])),
    'opposite replay',l.oppositeReplay);
  for(const k of ['ancestor','founder','best']) {
    const p=s[k];
    console.log(k,'positive/both/n',p.good,p.both,p.n,'contrast',p.meanContrast.toFixed(3),
      'branches/deaths',p.branches,p.deaths);
  }
  console.log('one spatial arbor',l.single.map(p=>[p.food,+p.meanContrast.toFixed(3)]));
}
if(require.main===module) {
  const file=process.argv[2],ws=worlds(650065,128,true);
  const lines=[11,29,47].map(seed=>{
    const line=test(evolve(seed),ws);
    report(line); return line;
  });
  if(file) fs.writeFileSync(file,JSON.stringify({testSeed:650065,lines})+'\n',{flag:'wx'});
}
module.exports={worlds,live,assess,report,test,random,genome};
