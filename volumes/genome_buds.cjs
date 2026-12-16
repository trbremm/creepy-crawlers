/* One seed, no array of prescribed cells. Node 22. Run node volumes/genome_buds.cjs [new.json] */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {random,worlds}=require('./genome_foragers.cjs');
const {PI,sin,cos,tanh,hypot,min,max,abs}=Math;
const T=80;
const genes={
  heading:PI, fork:PI, sweep:PI, spin:.17, step:[.75,2.1], divide:[1.1,2.35],
  phase:PI, shift:PI, sibling:PI, affinity:PI, wire:[1.15,3.25],
  hunger:.65, gain:3.8, self:2.5, bias:.55
};
function mutate(r,base) {
  const g={};
  for(const [key,b] of Object.entries(genes)){
    const [lo,hi]=Array.isArray(b)?b:[-b,b];
    if(!base||r()<.012) g[key]=lo+r()*(hi-lo);
    else g[key]=max(lo,min(hi,base[key]+(r()<.22?(r()+r()-1)*.18*(hi-lo):0)));
  }
  if(base?.council)g.council=require('./claims.cjs').inherit(r,base.council);
  return g;
}
function cell(g,id,parent,x,y,dir,phase,e){
  return {id,parent,x,y,dir,phase,e,age:0,children:0,signal:0,next:0,incoming:[],
    claim:0,scent:0,send:sin(phase),bid:1+g.hunger*cos(phase)};
}
// Affinity is directional. No mandatory edge, even between parent and child.
function dock(g,src,dst,d){
  if(d<g.wire*(.8+.35*cos(src.phase-dst.phase+g.affinity))) dst.incoming.push(src);
}
function bud(g,c,cells,id) {
  const x=c.x+g.step*cos(c.dir), y=c.y+g.step*sin(c.dir);
  c.dir+=g.sweep;
  for(const o of cells) if(o.e>0 && (x-o.x)**2+(y-o.y)**2<.55**2) return false;
  const phase=c.phase+g.shift+c.children*g.sibling;
  const child=cell(g,id,c.id,x,y,c.dir-g.sweep+g.fork,phase,.7);
  for(const o of cells) if(o.e>0) {
    const d=hypot(o.x-x,o.y-y);
    dock(g,o,child,d);dock(g,child,o,d);
  }
  c.e-=.92; c.children++;
  cells.push(child);
  return true;
}
function state(t,cells,bank,x,y,h,fx,fy,food,turn) {
  return {t,bank,x,y,h,fx,fy,food,turn,cells:cells.map(c=>({
    id:c.id,parent:c.parent,x:c.x,y:c.y,e:c.e,dir:c.dir,signal:c.signal,
    scent:c.scent,send:c.send,inputs:c.incoming.map(o=>o.id)}))};
}
function expressReplacement(rule, traffic, previous) {
  return !!rule && rule.polarity*(rule.change ? traffic-previous : traffic) > rule.threshold;
}
function live(g,w,mode='live',meter=null,trace=null,stock=26,audit=null,trial=null){
  const fraction=g.council?.fraction??.5;
  if(!Number.isFinite(fraction)||fraction<0||fraction>1)throw Error('Invalid council fraction');
  const regulator=g.council && require('./claims.cjs');
  const flux=mode==='lean' ? .36 : mode==='rich' ? .72 : .54;
  let cells=[cell(g,0,-1,0,0,g.heading,g.phase,1.8)];
  let x=0,y=0,h=0,food=0,[fx,fy]=w[0],bank=stock,nextId=1,spent=0;
  let exposures=0,changed=0,totalChange=0,peak=1,maxSpan=0,traffic=0,links=0;
  const stop=trial ? trial.start+40 : T;
  let launched=false, replaced=false, previous=0;
  for(let t=0;t<stop;t++){
    if(trial && t===trial.start) trial.origin={x,y,h,food};
    const dx=fx-x,dy=fy-y,u=dx*cos(h)+dy*sin(h),v=dy*cos(h)-dx*sin(h);
    let launch=false;
    if(trial?.chooser && (trial.organ ? !launched : trial.onset===Infinity)){
      // The chooser only samples scent. Its single bit may start one pulse.
      const sample=(a,b)=>12/(12+(u-a)**2+(v-b)**2);
      if(trial.chooser(sample,food===0)){
        if(trial.organ) launch=launched=true;
        else trial.onset=t;
      }
    }
    if(trial && t===trial.onset) trial.connected=!!(cells[0]?.id===0 && cells[0].incoming.length);
    // Sample the founder's existing inputs before this tick's launch enters any cell.
    // The intervention hook affects only this readout, never the steering calculation.
    let request=false;
    if(g.replacement || trial?.regulatorInput){
      const links=cells[0]?.id===0 ? cells[0].incoming : [];
      const mean=links.reduce((sum,c)=>sum+c.signal,0)/max(1,links.length);
      const traffic=trial?.regulatorInput ? trial.regulatorInput(mean) : mean;
      request=!replaced && cells[0]?.id===0 && expressReplacement(g.replacement,traffic,previous);
      previous=traffic;
      if(request) replaced=true;
    }
    // Only the launch bit reaches the pulse circuitry. Request selects its layout.
    const pulse=trial?.organ ? Number(trial.organ(launch,request)) :
      (trial && t>=trial.onset && t<trial.onset+4 ? 1 : 0);
    let claims=0,steer=0;
    for(const c of cells){
      const sx=mode==='center'?0:c.x, sy=mode==='center'?0:c.y;
      c.scent=12/(12+(u-sx)**2+(v-sy)**2);
      c.claim=c.bid*(.12+c.scent); claims+=c.claim;
      let incoming=0;
      for(const src of c.incoming){
        if(meter){links++;if(abs(src.signal)>1e-8)traffic++}
        if(mode==='mute'||(c.id!==0 && (mode==='star'||(mode==='lateral'&&src.id!==0)))) continue;
        incoming+=src.signal;
      }
      incoming/=max(1,c.incoming.length);
      c.next=c.send*tanh(c.scent+.01*(trial?.material?.point(c,c.signal)??0)+g.gain*incoming+(c.id===0?0:pulse));
      if(c.id===0){
        const local=g.bias+g.self*c.scent;
        steer=.65*tanh(local+g.gain*incoming);
        if(meter && c.incoming.length){
          // Same body and same pending messages, before a single resource update.
          const effect=abs(steer-.65*tanh(local));
          exposures++;changed+=Number(effect>.001);totalChange+=effect;
        }
      }
    }
    if(!Number.isFinite(steer+claims+bank+x+y+fx+fy)) throw Error('nonfinite world');
    if(trace) trace.push(state(t,cells,bank,x,y,h,fx,fy,food,steer));
    if(meter){
      meter.age[t]+=cells.length;
      for(const c of cells)for(const d of cells)if(c.id<d.id)
        maxSpan=max(maxSpan,(c.x-d.x)**2+(c.y-d.y)**2);
    }
    const supply=claims?min(bank,flux):0;
    const winner=regulator && cells.length ? regulator.elect(g,cells,supply,mode,meter?.votes) : null;
    bank-=supply;
    let deaths=0;
    for(const c of cells){
      c.signal=c.next; c.age++; c.dir+=g.spin*c.scent;
      if(g.council){
        c.e+=regulator.allocation(c,winner,supply,claims,fraction);
      }else c.e+=supply*c.claim/claims;
      const cost=min(c.e,.052+.006*g.step+.003*c.incoming.length+.02*abs(g.spin*c.scent));
      spent+=cost;c.e-=cost;
      if(regulator)regulator.accumulate(g,c);
      if(c.e<=0) deaths++;
    }
    if(deaths){
      cells=cells.filter(c=>c.e>0);
      for(const c of cells)c.incoming=c.incoming.filter(src=>src.e>0);
    }
    if(audit){
      if(bank===0 && audit.first===null) audit.first=t;
      if(audit.first===null) audit.before+=deaths;
      else audit.after+=deaths;
    }
    const before=cells.length;
    if(mode!=='sterile') for(let i=0;i<before;i++){
      const c=cells[i];
      if(c.e>=g.divide && bud(g,c,cells,nextId)){
        if(g.council)c.wait=0;
        nextId++;spent+=.22;
      }
    }
    peak=max(peak,cells.length);
    h+=steer;x+=.42*cos(h);y+=.42*sin(h);
    if(trial?.path && t>=trial.start) trial.path.push([x,y]);
    if((fx-x)**2+(fy-y)**2<=.8**2){
      food++;bank+=5;
      fx=x+w[food][0];fy=y+w[food][1];
    }
    if(meter){
      const balance=bank+spent+cells.reduce((s,c)=>s+c.e,0)-(stock+1.8)-5*food;
      assert(abs(balance)<1e-8);
    }
  }
  if(trial) trial.end={x,y,h,food};
  if(meter) meter.runs.push({food,births:nextId-1,deaths:nextId-cells.length,
    end:cells.length,peak,span:Math.sqrt(maxSpan),links,traffic,exposures,changed,totalChange});
  return food;
}
function rank(pop,ws){
  return pop.map(p=>({...p,food:ws.reduce((s,w)=>s+live(p.g,w),0)})).sort((a,b)=>b.food-a.food);
}
function evolve(seed){
  const r=random(seed), founders=Array.from({length:48},(_,id)=>({id,g:mutate(r)}));
  let pop=founders;
  const curve=[];
  for(let gen=0;gen<40;gen++){
    const ranked=rank(pop,worlds(seed*100000+gen,12));
    curve.push([ranked[0].food,ranked.reduce((s,p)=>s+p.food,0)/48]);
    if(gen===39){pop=ranked;break}
    pop=Array.from({length:48},(_,i)=>{
      if(i<4)return ranked[i];
      const p=ranked[Math.floor(8*r())];
      return {id:p.id,g:mutate(r,p.g)};
    });
  }
  const qualifier=worlds(seed*200000,48);
  const best=rank(pop.slice(0,8),qualifier)[0];
  return {seed,curve,best,ancestor:founders[best.id],founder:rank(founders,qualifier)[0]};
}
function replay(line,ws){
  const tests={},trace=[];
  for(const mode of ['ancestor','founder','live','sterile','mute','star','lateral','center','lean','rich']){
    const g=(mode==='ancestor'||mode==='founder'?line[mode]:line.best).g;
    const m={runs:[],age:Array(T).fill(0)};
    ws.forEach((w,i)=>live(g,w,mode,m,mode==='live'&&i===0?trace:null));
    tests[mode]=m;
  }
  return {...line,tests,trace};
}
function summarize(line){
  console.log('line',line.seed,'ancestor id',line.best.id);
  for(const [name,m] of Object.entries(line.tests)){
    const sum=k=>m.runs.reduce((a,b)=>a+b[k],0);
    const mean=k=>(sum(k)/m.runs.length).toFixed(2);
    console.log(name,sum('food'),'born/dead/peak/end/span',...['births','deaths','peak','end','span'].map(mean));
    if(name==='live') console.log('age 0/8/24/48/79',...[0,8,24,48,79].map(t=>(m.age[t]/m.runs.length).toFixed(2)),
      'links/active/seedTicks/changed',...['links','traffic','exposures','changed'].map(sum));
  }
}
if(require.main===module){
  const ws=worlds(660066,128,true);
  const lines=[11,29,47].map(seed=>{
    const line=replay(evolve(seed),ws);
    summarize(line);return line;
  });
  if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({testSeed:660066,lines})+'\n',{flag:'wx'});
}
module.exports={live,evolve,replay,summarize,mutate,cell,bud,expressReplacement};
