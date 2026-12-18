import {bench} from './question_buds.mjs';
import {develop,geometry} from '../volumes/curved_inquiry.mjs';
export function run(job){
  const out=bench(develop,job);
  const nodes=out.state.nodes;
  const links=geometry(nodes,job.board.growth,job.opts);
  const errors=links.flatMap((pair,i)=>pair.filter((x,k)=>x!==nodes[i].children[k]));
  // Read only. Sweep all four held ternary displacements after the exam.
  const reached=new Set();
  for(let code=0;code<81;code++){
    let i=0;
    for(let t=0;t<nodes.length && links[i];t++){
      const n=nodes[i], value=Math.floor(code/(3**n.axis))%3;
      const next=links[i][Number(value>=n.threshold)];
      if(next<0) break;
      i=next;
    }
    reached.add(i);
  }
  out.audit={contexts:reached.size,root:links[0]??[],lost:errors.filter(x=>x<0).length,
    crossed:errors.filter(x=>x>=0).length};
  return out;
}
