// Step the shipped T1 ring worker (curious core + seams or resistance) and return every
// internal state, so the theory can be checked against the real code, step by step.
import {createInterface} from 'node:readline';
import engine from '../docs/memory/engine.js';
const cores={seams:await import('../volumes/seams.mjs'),resistance:await import('../volumes/resistance.mjs'),
  fixed:await import('../volumes/curious.mjs')};

function grow(develop,board,saved){
  const {gene,consts,part}=board.memory;
  engine.load(consts);
  const {rings,...state}=saved??{};
  const core=develop(board,saved?state:undefined);
  const cells=gene.axes.map((_,i)=>{
    const cell=new engine.BitRing(part,gene.slices);
    if(rings){cell.ha.set(rings[i][0]);cell.hb.set(rings[i][1]);}
    return cell;
  });
  return {
    sense(sample,cut={}){
      const ports={...sample.ports};
      const memory=cells.flatMap((cell,i)=>cell.step(Math.tanh(sample.velocity[i]/gene.write_scale)));
      if(!cut.rings)ports.ring_memory=memory;
      return {...core.sense({...sample,ports},cut),memory};
    },
    save(){return {...core.save(),rings:cells.map(c=>[Array.from(c.ha),Array.from(c.hb)])};}
  };
}
let board,brain;
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  if(q.board)board=q.board;
  brain=grow(cores[q.core??'seams'].develop,board,q.saved);
  const rows=[];
  for(const x of q.samples){
    const r=brain.sense(x,q.cut??{});
    const row={speed:r.speed,heading:r.heading,input:r.input};
    if(q.trace){const s=brain.save();row.bend=s.bend;row.familiar=s.familiar;
      if(s.seams){row.load=s.seams.load;row.sign=s.seams.sign;row.resistance=s.seams.resistance;}
      row.memory=r.memory;}
    rows.push(row);
  }
  console.log(JSON.stringify({rows,state:brain.save()}));
}
