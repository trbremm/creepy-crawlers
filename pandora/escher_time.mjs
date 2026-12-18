import {develop} from '../volumes/escher.mjs';
import {organs} from './escher_wings.mjs';

// Each loop has a high and a low arch. Length comes from actual lattice
// steps. One new edge per tick. The returning pen takes the other arch.
export function itinerary(shape,bits){
  const path=[[0,0]];
  function edge(dx,dy,n){
    while(n--){
      const [x,y]=path.at(-1);
      path.push([x+dx,y+dy]);
    }
  }
  for(const sign of [1,-1]){
    for(const i of sign===1?[0,1,2]:[2,1,0]){
      const side=sign*(bits[i]?1:-1);
      const h=side>0?shape[i]:1;
      edge(sign,side,1);
      edge(0,side,h-1);
      edge(sign,0,8);
      edge(0,-side,h-1);
      edge(sign,-side,1);
    }
  }
  return path;
}

export function search(board,memory,rank,shape,cut={}){
  const ask=organs(board,memory);
  const pupil=develop(board,rank);
  const cache=new Map();
  function better(a,b){
    if(cut.rule)return a<b;
    const key=a*10+b;
    if(!cache.has(key)){
      const eye=Array.from({length:25},(_,i)=>Number(i<8?i<a:i<16&&i-8<b));
      cache.set(key,pupil.look(eye,{muteMotor:cut.mute}).action===1);
    }
    return cache.get(key);
  }
  const options=Array.from({length:8},(_,n)=>{
    const bits=[n>>2,(n>>1)&1,n&1];
    return {bits,path:itinerary(shape,bits)};
  });
  const gates=cut.local?[1]:cut.tip?[3]:cut.hidden?[3,2]:[3,2,1];
  if(cut.near)gates.reverse();
  const probes=[];
  for(const j of gates){
    const times=options.map(o=>o.path.findIndex(([x,y])=>x===10*j&&y===0));
    const ticks=times.map(t=>cut.strobe?5*Math.ceil(t/5):t);
    for(const t of [...new Set(ticks)].sort((a,b)=>a-b))
      probes.push({j,t,hit:times.map(v=>Number(v<=t))});
  }
  const memo=new Map();
  // Supplied minimax recursion. Comparisons are learned. Neither branch
  // sees the real film until a single question has been selected.
  function imagine(ids,h){
    const key=h+":"+ids.join("");
    if(memo.has(key))return memo.get(key);
    let best={loss:cut.resolve&&ids.length===1?0:ids.length};
    if(h&&ids.length>1){
      for(const q of probes){
        const groups=[0,1].map(v=>ids.filter(i=>q.hit[i]===v));
        if(groups.some(g=>!g.length))continue;
        const ends=groups.map(g=>imagine(g,h-1).loss);
        const loss=cut.resolve?ends[0]+ends[1]:Math.max(...ends);
        // A nonempty unresolved group always contains at least two paths.
        if(better(loss||1,best.loss||1))best={loss,q,groups};
      }
    }
    memo.set(key,best);
    return best;
  }
  function draw(ids){
    // Frozen wing axis motors choose the supported side at each fork.
    const bits=[0,1,2].map(j=>{
      const votes=[0,1].map(b=>Number(!ids.some(i=>options[i].bits[j]===b)));
      const port=ask("axis",...votes);
      return port===1?0:port===2?1:null;
    });
    if(bits.includes(null))return {bits,path:null};
    const path=itinerary(shape,bits).filter(()=>ask("mark",1)===1);
    return {bits,path};
  }
  function follow(see){
    let ids=options.map((_,i)=>i);
    const log=[];
    for(let k=3;k>0;k--){
      const {q,groups,loss}=imagine(ids,cut.greedy?1:k);
      if(!q)break;
      const got=ask("mark",see(q.j,q.t));
      ids=groups[got];
      log.push({j:q.j,t:q.t,got,loss,left:ids.length});
    }
    return {log,left:ids.length,...draw(ids)};
  }
  return {follow};
}

export function run({board,memory,rank,shape,cut,films}){
  const eye=search(board,memory,rank,shape,cut);
  return films.map(film=>eye.follow((j,t)=>film[j-1][t]));
}
