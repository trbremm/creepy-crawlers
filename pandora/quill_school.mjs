/** Dreamscape guest. One-dimensional toy body, 50 Hz, shared landscape.
 * A meal ahead, retreat behind. Only two compatible ports are attached. */
import {landscape} from './dreamscape_school.mjs';
import {Pupil} from '../volumes/quill_school.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const {card,seed,mirror,links,rooms,train,blind=false,strong=false,restart=true}=JSON.parse(readFileSync(0,'utf8'));
const skills=new Set(['seek','flee']);
function run(mask,real,initial){
  const shift=Math.sin(seed*43+mask);
  const surface=landscape(seed,mask,[.04*shift,.03*shift]);
  const eye=Number(real)!==mirror ? 1 : 0;
  let q=new Pupil(card,initial,train);
  const warm=24+seed%9;
  let pos=.12, turned=null, start, distance=0;
  const actions=[];
  for(let t=-warm;t<18;t++){
    if(t===0) start=pos;
    const x=Array(22).fill(0);
    x[2]=Math.min(1,pos*3);
    const flash=mask&4 ? 4 : 3;
    if(t>=0 && (t<flash || real)){
      x[5]=t<flash ? (strong ? .39 : .31)+.012*shift+.008*(pos-.12) : .6;
      x[3]=blind ? .5 : 1-eye;
      x[4]=blind ? .5 : eye;
    }
    const body={hunger:(mask&4) ? .85 : .35,cold:0};
    const action=q.step(x,body,skills);
    if(t===-1) assert.equal(action,'seek');
    if(t>=0){
      actions.push(action);
      if(action==='flee') turned??=t;
    }
    const p=[pos,.09], slope=(surface.height([pos+.001,.09])-surface.height(p))/.001;
    pos+=.001*(action==='seek'?1:action==='flee'?-1:0)*
      (.75+.25*surface.friction(p)/.32)-.001*slope;
    if(t===7) distance=pos-start;
    if(restart && t===2){
      const clone=new Pupil(card,initial,train).restore(JSON.parse(JSON.stringify(q.save())));
      assert.equal(JSON.stringify(clone.save()),JSON.stringify(q.save()));
      q=clone;
    }
  }
  // Score outside the brain. A late retreat is recorded even after a miss.
  const pass=real ? turned!==null && turned<=3 && distance<0 :
    actions.every(a=>a==='seek') && distance>.005;
  return {mask,real,turned,pass,mm:Math.round(distance*10000)/10,links:q.links};
}
let memory=links;
const rows=[];
for(const mask of rooms){
  for(const real of (seed%2?[true,false]:[false,true])){
    const row=run(mask,real,memory);
    if(train) memory=row.links;
    delete row.links;
    rows.push(row);
  }
}
console.log(JSON.stringify({links:memory,rows}));
