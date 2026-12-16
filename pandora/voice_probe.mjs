import assert from 'node:assert/strict';
import {tissue,develop} from '../volumes/voice.mjs';
import {develop as spark} from '../volumes/effort.mjs';
import {develop as yang} from '../volumes/yang.mjs';
import {encode} from './prism_arena.mjs';

const peak=xs=>Math.max(...xs.flat(Infinity).map(Math.abs));
const dist=(a,b)=>peak(a.flat().map((x,i)=>x-b.flat()[i]));
const pulse=code=>code===null?{}:{message:[code]};

export function bench(g){
  function response(code,state,cut={},steps=18){
    const t=tissue(g,state);
    return Array.from({length:steps},(_,i)=>t.step(i?{}:pulse(code),cut));
  }
  const waves=g.inputs.map((_,i)=>response(i));
  const arrivals=waves.map(w=>w.findIndex(v=>peak(v)>0));
  assert.ok(arrivals.every(x=>x>=2));
  assert.equal(peak(response(null)),0);
  assert.equal(peak(response(0,undefined,{split:true})),0);
  let minDistance=Infinity;
  for(let i=0;i<8;i++){
    for(let j=0;j<i;j++)minDistance=Math.min(minDistance,dist(waves[i],waves[j]));
    const other=waves[(i+4)%8];
    assert.ok(peak(waves[i].map((r,k)=>r.map((v,j)=>v+other[k][j])))<1e-10);
  }
  assert.ok(minDistance>1e-6);
  // One normal reverses signed strain, two normals restore it.
  function join(n){
    const t=tissue({...g,copy:-( (-1)**n )});
    return waves[0].map((_,i)=>t.step(i?{}:{applied_ir:[0,1,0,0,0]}));
  }
  assert.deepEqual(join(0),join(2));
  assert.ok(peak(join(1).map((r,k)=>r.map((v,j)=>v+waves[0][k][j])))<1e-10);
  const a=tissue(g),b=tissue(g);
  for(let k=0;k<32;k++){
    a.step(pulse(0));b.step(pulse(4));
  }
  const still=s=>{
    s.x.fill(0);s.v.fill(0);return s;
  };
  const first=still(a.save()),second=still(b.save());
  const read=s=>response(0,s,{noWrite:true});
  const retained=dist(read(first),read(second));
  assert.ok(retained>1e-6);
  const erased=structuredClone(first);
  erased.load.fill(0);
  assert.deepEqual(read(erased),read(undefined));
  const halfway=a.save(),copy=tissue(g,halfway);
  assert.deepEqual(a.step(pulse(7)),copy.step(pulse(7)));
  assert.deepEqual(a.save(),copy.save());
  assert.throws(()=>tissue(g,{...halfway,load:[]}));
  assert.throws(()=>a.step(pulse(8)));
  return {arrivals,minDistance,retained,naive:peak(read(undefined)),
          sameSite:peak(read(first)),oppositeSite:peak(read(second)),
          waves,edges:g.edges.length};
}

// An exact single-message intervention. Keep all later inputs including
// the historical copy and LED feedback fixed. Look at the first changed symbol.
export function single(grow,boards,rows,choice=null){
  const events=[];
  for(const [i,board] of boards.entries()){
    if(choice&&choice.i!==i)continue;
    const make=state=>grow(board,state,(b,s)=>develop(b,s,i?yang:spark));
    const live=make(),cut={eye:i===1},prior=[];
    const packets=rows.map(({k,row})=>{
      const b=row[i],prev=rows[k-1]?.row[i],velocity=b.v;
      const [speed,deg]=prev?.cmd??[0,0];
      const ports={velocity,speed:[Math.hypot(...velocity)],
        acceleration:velocity.map((x,j)=>10*(x-(prev?.v[j]??0))),
        applied_roll:[Math.cos,Math.sin].map(f=>f(deg*Math.PI/180)*(speed/936))};
      if(prev?.tx)ports.applied_ir=prev.tx;
      if(b.led)ports.applied_leds=b.led;
      if(b.rx!==null)ports.message=[b.rx];
      return {t:k/10,light:b.light,velocity,ports};
    });
    const symbol=r=>encode(r.actions.ir)?.[0]??null;
    const originals=packets.map((p,k)=>{
      if(choice?k===choice.tick:k<40)prior[k]=live.save();
      const r=live.sense(p,cut);
      assert.deepEqual(encode(r.actions.ir),rows[k].row[i].tx);
      return r;
    });
    let tested=0;
    outer:for(let k=choice?.tick??1;k<(choice?choice.tick+1:40);k++){
      const code=packets[k].ports.message?.[0];
      if(!choice&&(code===undefined||code===3))continue;
      tested++;
      const fork=make(prior[k]),delta=[];
      const changed={...packets[k].ports};
      if(choice?.channel===null)delete changed.message;
      else changed.message=[choice?.channel??3];
      for(let j=k;j<Math.min(k+20,packets.length);j++){
        const p=packets[j],a=originals[j];
        const b=fork.sense(j===k?{...p,ports:changed}:p,cut);
        delta.push({tick:j,live:symbol(a),fork:symbol(b),
          liveByte:a.actions.ir[0],forkByte:b.actions.ir[0],peakStrainDelta:dist(a.voice,b.voice)});
        if(symbol(a)!==symbol(b)){
          assert.ok(j-k>=2);
          if(!choice){events.push({i,k,code,tested,delta});break outer;}
        }
      }
      if(choice)events.push({i,k,code:code??null,tested,delta});
    }
    if(!events.some(e=>e.i===i))events.push({i,tested,delta:[]});
  }
  return events;
}
