/* One-way flow carries the animal forward. Its own steering changes the next smell.
   Run node volumes/development.cjs fit NEW.json, then test FROZEN.json NEW.json. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {cell,bud}=require('./genome_buds.cjs');
const memory=require('./results/development_memory.json');

// BEGIN live
function pond(w,straight=false) {
  const pellet=(x,y,flavor,late)=>({x,y,flavor,late,eaten:false});
  return [pellet(1.28,0,w.first,false),pellet(2.24,0,-w.first,false),
    pellet(w.x,straight?0:w.y,w.top,true),pellet(w.x+(straight?1:0),straight?0:-w.y,-w.top,true)];
}

function hatch(g,w,mode='normal',straight=false,material=null) {
  const recipe={...g,heading:Math.PI/2,sweep:Math.PI,fork:0,shift:Math.PI/2,
    hunger:0,affinity:0};
  const cells=[],food=pond(w,straight);
  let t=0,x=0,y=0,early=0,late=0,energy=0,switchAt=null;
  let organ={stage:0,state:memory.start[0]},attached=false;
  function grow(){
    if(!cells.length) cells.push(cell(recipe,0,-1,0,0,recipe.heading,0,0));
    else if(cells.length<3){
      cells[0].e=energy;
      bud(recipe,cells[0],cells,cells.length);
    }
  }
  function replace(how){
    const raw=how==='cold' ? memory.start[1] :
      memory.transfer[how==='flip' ? -organ.state : organ.state];
    organ={stage:1,state:raw};
    switchAt=t;
  }
  if(mode==='birth'){
    for(let i=0;i<3;i++){energy=1;grow();}
    if(cells.length===3)replace('cold');
  }
  function step(){
    // Nutrients and cell count are the only developmental inputs.
    if(g.grow && mode!=='juvenile' && cells.length<3){
      energy+=w.supply;
      if(energy>=g.divide){
        grow();energy-=g.divide;
        if(cells.length===3 && g.take && mode!=='retain'){
          if(mode==='attach') attached=true;
          else replace(mode==='cold'||(!g.copy && mode!=='warm')?'cold':mode);
        }
      }
    }
    // The sample is available once, never replayed to the growing organ.
    const [state,taste]=memory.steps[organ.stage][organ.state][t===0?(w.taste===1?3:2):0];
    organ.state=state;
    for(const c of cells.slice(1)){
      let level=0;
      if(!straight && mode!=='blind'){
        for(const p of food)if(p.late && !p.eaten){
          const d2=(x+c.x-p.x)**2+(y+c.y-p.y)**2;
          level+=p.flavor*Math.exp(-d2/8);
        }
      }
      c.signal=c.send*Math.tanh(level+(material?.point(c,c.signal)??0));
    }
    const links=cells[0]?.incoming??[];
    const input=links.reduce((a,c)=>a+c.signal,0)/Math.max(1,links.length);
    const enabled=mode!=='wait'||organ.stage===1;
    const turn=organ.stage || attached ? .38*Math.tanh(g.gain*taste*input) : 0;
    const bites=[];
    for(const p of food) if(enabled && !p.eaten && taste===p.flavor &&
        (x-p.x)**2+(y-p.y)**2 <= (p.late?.62:.28)**2){
      p.eaten=true;bites.push(p.flavor);
      // Only the scorer sees the original target after the sample.
      if(p.flavor===w.taste){if(p.late)late++;else early++;}
    }
    const frame={t,x,y,stage:organ.stage,state,taste,turn,early,late,input,bites,
      count:cells.length,contacts:links.length};
    x+=.32;y+=turn;t++;
    return frame;
  }
  return {step,cells,food,get switchAt(){return switchAt;},get attached(){return attached;},
    setMode(next){if(cells.length<3)mode=next;}};
}
// END live

function swim(g,w,mode='normal',trace=null,straight=false){
  const animal=hatch(g,w,mode,straight);
  let frame;
  for(let i=0;i<40;i++){frame=animal.step();if(trace)trace.push(frame);}
  return {early:frame.early,late:frame.late,at:animal.switchAt};
}
function scenes(seed,n){
  const r=random(seed),ws=[];
  for(let i=0;i<n;i++){
    const base={x:8.6+2.6*r(),y:1.55+1.6*r(),first:r()<.5?1:-1,supply:.16+.12*r()};
    for(const top of [-1,1]) for(const taste of [-1,1])ws.push({...base,top,taste});
  }
  return ws;
}
function founder(r){
  return {grow:false,take:false,copy:false,step:.5+r(),wire:.7+1.6*r(),
    sibling:2*Math.PI*r(),gain:12*r()-6,divide:.92+.3*r()};
}
function mutate(r,g){
  const child={...g},fresh=founder(r);
  for(const k of ['grow','take','copy'])if(r()<.16) child[k]=!g[k];
  for(const k of ['step','wire','sibling','gain','divide'])if(r()<.2) child[k]=fresh[k];
  return child;
}
function select(seed,drift=false){
  const r=random(seed),curve=[];
  let pop=Array.from({length:32},()=>({g:founder(r),history:[]}));
  for(let gen=0;gen<16;gen++){
    const ws=scenes(8600000+seed*100+gen,5);
    for(const p of pop){
      p.meals=ws.reduce((a,w)=>{const s=swim(p.g,w);return a+s.early+s.late;},0);
      p.draw=r();
    }
    pop.sort((a,b)=>(drift?0:b.meals-a.meals)||a.draw-b.draw);
    curve.push({gen,top:pop[0].meals,mean:pop.reduce((s,p)=>s+p.meals,0)/pop.length,
      warm:pop.filter(p=>p.g.grow&&p.g.take&&p.g.copy).length});
    if(gen===15)break;
    pop=Array.from({length:32},(_,i)=>{
      const p=pop[i<4?i:Math.floor(8*r())];
      return {g:i<4?p.g:mutate(r,p.g),history:[...p.history,p.g]};
    });
  }
  return {seed,curve,genome:pop[0].g,lineage:[...pop[0].history,pop[0].g]};
}
const seeds=[11,29,47];
function fit(){
  const lines=seeds.map(seed=>({selected:select(seed),drift:select(seed,true)}));
  for(const l of lines)console.log(l.selected.seed,l.selected.genome,l.selected.curve.at(-1));
  return {memory:memory.plan,lines};
}
function test(freeze){
  assert.equal(freeze.memory,memory.plan);
  const ws=scenes(860099,64);
  const lines=freeze.lines.map(({selected,drift})=>{
    const g=selected.genome,results={};
    for(const mode of ['normal','juvenile','retain','warm','cold','blind','flip','birth','wait','drift']){
      const runs=ws.map(w=>mode==='drift'?swim(drift.genome,w):swim(g,w,mode));
      const times=runs.map(r=>r.at).filter(n=>n!==null);
      results[mode]={early:runs.reduce((a,r)=>a+r.early,0),late:runs.reduce((a,r)=>a+r.late,0),
        switches:times.length,range:times.length?[Math.min(...times),Math.max(...times)]:null};
    }
    let reversals=0,straight=0,firstGain=null;
    for(const [i,w] of ws.entries()){
      const trace=[];
      const result=swim(g,w,'normal',trace);
      if(swim(g,w,'normal',null,true).late)straight++;
      if(result.at===null)continue;
      const first=(world,mode)=>{
        const frames=[];swim(g,world,mode,frames);
        assert.deepEqual(frames.slice(0,result.at).map(f=>[f.x,f.y]),trace.slice(0,result.at).map(f=>[f.x,f.y]));
        return frames[result.at].turn;
      };
      const mirror={...w,top:-w.top};
      const a=first(w,'warm'),b=first(w,'flip'),c=first(mirror,'warm'),d=first(mirror,'flip');
      if(a!==0 && Math.abs(a+b)<1e-12 && Math.abs(a+c)<1e-12 && Math.abs(a-d)<1e-12) reversals++;
      if(!firstGain && result.late && !swim(g,w,'cold').late && !swim(g,w,'blind').late)
        firstGain={i,w,trace};
    }
    console.log(selected.seed,results,{reversals,straight,example:firstGain?.i});
    return {seed:selected.seed,results,reversals,straight,firstGain};
  });
  return {seed:860099,worlds:ws.length,lines};
}
if(require.main===module){
  const [action,file,out]=process.argv.slice(2);
  assert(['fit','test'].includes(action));
  const result=action==='fit'?fit():test(JSON.parse(fs.readFileSync(file,'utf8')));
  fs.writeFileSync(action==='fit'?file:out,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
}
module.exports={hatch,scenes,swim};
