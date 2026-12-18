import {Anticipation} from '../volumes/quill_anticipation.mjs';
import {landscape} from './dreamscape_school.mjs';
import '../docs/critters/fork.js';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const {card,seed,saved,mask,mirror,trial,block,contacts,adapt,frozenOnly}=JSON.parse(readFileSync(0,'utf8'));
const brain=new QuillFork(card,saved?.seed??seed,saved?.w);
const random=()=>{rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296;};
let rng=(seed+100003*(block??0))>>>0;
const bit=()=>Number(random()>.5);
const names=['west','east','pine','fern','ridge','rest'];
const surface=landscape(seed,mask,[.04*Math.sin(seed),.03*Math.cos(seed)]);
// Six radial paths. Integrate ground work as the body crosses each path.
function traverse(m,layout,rough){
  if(m===5)return 0;
  let work=0;
  const theta=m*Math.PI*.4;
  for(let i=1;i<=8;i++){
    const p=[.1+.003*i*Math.cos(theta)+.02*layout,.09+.003*i*Math.sin(theta)];
    const slip=1-surface.friction(p)/.32;
    const rise=Math.abs(surface.height(p));
    work+=(1+.14*slip+100*rise)/8;
  }
  return work*[.12,.12,.105,.105,.075,0][m]*(rough && m===4?6:1);
}
function visit(world,options={}){
  const {food,wind,decoy,layout}=world;
  const {train=false,need=1,visible=0,rough=false,cut=-1}=options;
  let sense=visible===2 ? 3+food : visible===1 ? 1+wind : 0;
  let effort=0,ate=0;
  const path=[];
  for(let n=0;n<5;n++){
    const {motor:m}=brain.fire(sense,need,train,cut);
    const cost=traverse(m,layout,rough);
    effort+=cost;
    path.push(names[m]);
    // The wrong lookout has equal odor intensity but an unrelated source.
    let after=null;
    if(m===4)after=1+(options.scrambleWind?1-wind:wind);
    if(m===2||m===3){
      const plume=(m-2)===(wind^mirror) ? food : decoy;
      after=3+(options.scrambleOdor ? 1-plume : plume);
    }
    if(m<2)ate=Number(m===food);
    if(train)brain.update(sense,m,options.noMeal?0:ate,cost,after);
    if(after===null)break;
    sense=after;
  }
  if(train && card.delayed)brain.settle(ate);
  return {path,ate,effort:+effort.toFixed(5)};
}
if(!trial){
  let failures=0;
  for(let n=0;n<1200;n++){
    const world={food:bit(),wind:bit(),decoy:bit(),layout:random()};
    const visible=n%4===0 ? 2 : n%4===1 && !(mask&4) ? 1 : 0;
    const r=visit(world,{train:true,visible,rough:adapt==="rough",noMeal:adapt==="empty"});
    failures+=1-r.ate;
  }
  console.log(JSON.stringify({saved:brain.save(),failures}));
}else{
  const start=brain.save();
  function approach(ear){
    const q=new Anticipation(card.parent,contacts);
    const skills=new Set(['warm','seek']);
    let movement=0;
    for(let t=-22;t<=12;t++){
      const x=Array(22).fill(0);
      if(t===0)x[16+ear]=1;
      if(q.step(x,{hunger:.32,cold:.48},skills)==='seek')movement++;
    }
    return {movement,need:Math.min(1,3*q.organ.read({}).strain)};
  }
  const alert=approach(0), relief=approach(1);
  const arms={hidden:{},wind:{visible:1},odor:{visible:2},noRidge:{cut:4},
    wrongWind:{scrambleWind:true},wrongOdor:{scrambleOdor:true},
    sated:{need:0},future:{need:alert.need},safe:{need:relief.need}};
  function evaluate(opts){
    const rows=[];
    for(let i=0;i<32;i++){
      const world={food:i&1,wind:i>>1&1,decoy:i>>2&1,layout:(i>>3)/4};
      rows.push(visit(world,opts));
    }
    return {meals:rows.reduce((s,r)=>s+r.ate,0),
      work:+(rows.reduce((s,r)=>s+r.effort,0)/32).toFixed(4),
      paths:Object.fromEntries([...new Set(rows.map(r=>r.path.join('/')))].map(
        p=>[p,rows.filter(r=>r.path.join('/')===p).length]))};
  }
  const scores=Object.fromEntries(Object.entries(arms).map(([k,v])=>[k,evaluate(v)]));
  assert.deepEqual(start,brain.save());
  // Equal practice branches starting at this exact checkpoint. A separate
  // pupil encounters movement, sensory returns and costs with no digestion.
  const adaptResults={};
  for(const mode of (frozenOnly?[]:["level","rough","empty"])){
    brain.w=structuredClone(start.w);
    brain.seed=start.seed;
    if(mode==="empty")brain.w=brain.w.map(row=>row.map(()=>[0,0]));
    rng=seed;
    for(let n=0;n<1500;n++){
      const world={food:bit(),wind:bit(),decoy:bit(),layout:random()};
      visit(world,{train:true,visible:n%4===0?2:n%4===1?1:0,
        rough:mode==="rough",noMeal:mode==="empty"});
    }
    adaptResults[mode]={saved:brain.save(),score:evaluate({rough:mode==="rough"})};
  }
  console.log(JSON.stringify({alert,relief,scores,adaptResults}));
}
