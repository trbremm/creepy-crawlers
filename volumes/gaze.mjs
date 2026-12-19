import {develop as branching} from './cajal_stop.mjs';
import {artist} from './ink_eye.mjs';

// Two shared motor lanes bid to inspect a location or leave it alone.
// The same eye moves over all remembered strokes, irrespective of age.
export function gaze(board,hand,saved,focus,weights){
  const pen=artist(board.body,hand,saved,focus);
  const rank=branching(board.rank,weights);
  const memory=[],seen=new Set();
  function offer(input,teach,cut={}){
    rank.inspect(input,cut);
    return rank.choose([4,5],teach);
  }
  return {
    practice(input,missing){
      const {action}=offer(input,true);
      rank.finish(action===4?(missing?1:-.5):0,true);
    },
    save(){return rank.save();},
    draw(goal){
      const m=pen.stroke(goal);
      if(m&&memory.length<board.gene.capacity)memory.push({...m});
      return m;
    },
    begin(){seen.clear();},
    choose(view,mode){
      let score=0,index=-1;
      const bids=[];
      for(let j=0;j<memory.length;j++){
        if(seen.has(j)){bids.push(null);continue;}
        const i=mode==="reverse"?memory.length-1-j:j;
        const {loads}=offer(view(memory[i]),false,{split:mode==="split"});
        rank.finish(0,false);
        const net=loads[4]-loads[5];
        bids.push(net);
        if(net>score){index=j;score=net;}
      }
      if(mode==="nib")index=seen.size?-1:memory.length-1;
      if(mode==="tipOnly"&&index!==memory.length-1)index=-1;
      if(mode==="fixed")index=seen.size<2?seen.size:-1;
      if(index<0)return null;
      seen.add(index);
      return {index,m:memory[index],bids};
    },
    inspect(patch,mode){
      // The new motor has already bought the gaze. Reuse the frozen
      // Seebug return with a neutral first packet and the learned lens.
      pen.open(1,0,.2,false,"always");
      const act=pen.see(patch,.2,false,mode);
      pen.finish(0,false);
      return act;
    }
  };
}
