import {createInterface} from 'node:readline';
import net from 'node:net';
import {develop} from '../volumes/curious.mjs';
import engine from '../docs/memory/engine.js';
let attempts=0,brain;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};

function grow(board,saved){
  if(!board.memory)return develop(board,saved);
  const {gene,consts,part}=board.memory;
  engine.load(consts);
  const {rings,...state}=saved??{};
  const core=develop(board,saved?state:undefined);
  const cells=gene.axes.map((_,i)=>{
    const cell=new engine.BitRing(part,gene.slices);
    if(rings){
      cell.ha.set(rings[i][0]);
      cell.hb.set(rings[i][1]);
    }
    return cell;
  });
  return {
    sense(sample,cut={}){
      const ports={...sample.ports};
      const memory=cells.flatMap((cell,i)=>cell.step(Math.tanh(sample.velocity[i]/gene.write_scale)));
      if(!cut.rings && !sample.muteRings)ports.ring_memory=memory;
      const intent=core.sense({...sample,ports},cut);
      return {...intent,memory};
    },
    save(){return {...core.save(),rings:cells.map(c=>[Array.from(c.ha),Array.from(c.hb)])};}
  };
}
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  if(q.board)brain=grow(q.board,q.saved);
  const result=q.samples?{rows:q.samples.map(x=>brain.sense(x,q.cut)),state:brain.save(),attempts}:{attempts};
  console.log(JSON.stringify(result));
}

