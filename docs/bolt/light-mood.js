import {compareStrip} from './mood-strip.js';
import {starts} from './mood-weights.js';

export function score(input,params,buffers){
  let x=input;
  for(let k=0;k<params.length;k+=2){
    const w=params[k],b=params[k+1],y=buffers?.[k/2]??new Float64Array(b.length);
    for(let i=0;i<y.length;i++){
      let v=b[i];
      for(let j=0;j<x.length;j++)v+=w[i][j]*x[j];
      y[i]=k===params.length-2?v:Math.max(0,v);
    }
    x=y;
  }
  return x[0];
}

export function search(map,walk,model){
  const logits=new Float64Array(map.length);
  const buffers=[1,3,5].map(k=>new Float64Array(model[k].length));
  const first=walk.length-1;
  let best=0,index=-1,offset=0;
  for(let end=first;end<map.length;end++){
    const strip=compareStrip(map,end,walk);
    const v=score(strip.x,model,buffers);
    logits[end]=v;
    if(v>best){best=v;index=end;offset=strip.offset;}
  }
  if(index<0)return {index,offset,confidence:0};
  let sum=Math.exp(-best),near=0;
  for(let j=first;j<map.length;j++){
    const mass=Math.exp(logits[j]-best);
    if(Math.abs(j-index)<=1)near+=mass;
    sum+=mass;
  }
  return {index,offset,confidence:near/sum};
}

// Explicit scheduling scaffold. The three votes are a short memory of how
// often the same kind of evidence has been usable, not labels from the room.
export function makeMood(mode,start=0){
  let state=[1,0,0],skip=0,travel=0;
  const votesSeen=[],distance=[];
  return (map,walk,raw)=>{
    if(!distance.length)for(const s of map)distance.push((distance.at(-1)??0)+s.step);
    travel+=walk.at(-1).step;
    // Fixture-specific sensor floor. Motion alone can sometimes identify a
    // bend, but below this level there is no usable light for a comparison.
    if(walk.reduce((sum,w)=>sum+w.lux,0)/walk.length<9){
      state=[0,0,1];
      skip=0;
      votesSeen.length=0;
      return {index:-1,state,action:'Resting',calls:0,dim:true};
    }
    if(skip>0){
      skip--;
      return {index:-1,state,action:'Resting',calls:0};
    }
    const result=search(map,walk,starts[start].params);
    const {confidence,offset}=result;
    while(votesSeen.length&&travel-votesSeen[0].at>2.5)votesSeen.shift();
    const intercept=distance[result.index]-travel;
    const agreement=votesSeen.filter(v=>Math.abs(v.intercept-intercept)<.18).length;
    const settled=agreement>=Math.max(2,.55*votesSeen.length);
    if(confidence>.45)votesSeen.push({intercept,at:travel});
    const familiar=Math.exp(-((offset/15)**2));
    const votes=[confidence*familiar,confidence*(1-familiar),1-confidence];
    const rate=mode==='instant'||mode==='reactive'?1:.35;
    state=state.map((v,i)=>v+rate*(votes[i]-v));
    const action=mode==='relative'?'Investigating':
      ['Familiar','Investigating','Resting'][state.indexOf(Math.max(...state))];
    if(action==='Resting'&&['mood','pilot','reactive'].includes(mode))skip=2;
    const out={state,action,confidence,offset,calls:1,index:-1,settled};
    if(action==='Resting'||confidence<.55)return out;
    if((mode==='mood'||mode==='reactive')&&!settled)return out;
    if(action==='Familiar'){
      out.calls++;
      const id=raw();
      if(id>=0&&Math.abs(id-result.index)<=2)out.index=id;
    }else{
      out.index=result.index;
      out.adjusted=walk.map(w=>({...w,lux:w.lux-offset}));
    }
    return out;
  };
}
