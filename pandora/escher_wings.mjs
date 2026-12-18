// Joint addresses and two possible wire orders are supplied by the body.
// The two artists reuse the same local contacts at every depth.
import {develop} from '../volumes/escher.mjs';

export function organs(board, memory, cut={}) {
  const brains=Object.fromEntries(Object.entries(memory).map(([k,v])=>[k,develop(board,v)]));
  return (key,...values)=>{
    const eye=Array(25).fill(0);
    const sites=key==="bridge"?[11,13]:[6,8,16,18];
    values.forEach((v,i)=>eye[sites[i]]=v);
    return brains[key].look(eye,{muteMotor:cut.mute===key}).action;
  };
}

export function anatomy(ask,{badge,witness,span,extra=[]},cut={}) {
  const n=badge.length-1, factor=span/n;
  if(n<2||![n,factor].every(x=>Number.isSafeInteger(x)&&x>0&&(x&(x-1))===0) ||
     witness.length!==span+1)throw Error('expected two dyadic intervals');
  const levels=[];
  // Equality is represented by two different motor ports, 00 and 11.
  // The other two ports innervate the discrepancy channel.
  function compare(reversed) {
    let v=[[badge,witness],...extra].flatMap(([left,right])=>left.map((p,i)=>{
      const action=ask("pair",p,right[(reversed?n-i:i)*factor]);
      return [0,1,1,0,0][action];
    }));
    const trace=[v];
    while(v.length>1){
      const next=[];
      for(let i=0;i<v.length;i+=2)
        next.push(ask("pool",v[i],v[i+1]??0));
      v=next;trace.push(v);
    }
    levels.push(trace);
    return v[0];
  }
  const direct=compare(false), reflected=compare(true);
  const choice=ask(cut.tree?"pair":"axis",direct,reflected);
  if(choice===3 && n>2 && cut.tree>0){
    const children=[0,1].map(side=>{
      const i=side*n/2, j=side*span/2;
      return anatomy(ask,{badge:badge.slice(i,i+n/2+1),
        witness:witness.slice(j,j+span/2+1),span:span/2,
        extra:extra.map(([a,b])=>[a.slice(i,i+n/2+1),b.slice(j,j+span/2+1)])},{...cut,tree:cut.tree-1});
    });
    // The left interval owns the shared joint.
    const routes=Array(n+1).fill(null);
    for(const side of [0,1]){
      const offset=side*n/2;
      children[side].routes.forEach((source,i)=>{
        if(source==null || (side===1 && i===0))return;
        const j=i+offset, address=source+offset;
        routes[j]=address;
      });
    }
    return {choice,levels,children,routes};
  }
  const routes=[];
  // Divide the odd row into two equal ordered lists around its fixed centre.
  // Half-open virtual boundaries also address both outermost columns.
  function order(dst,src,width,depth){
    if(width===1){routes[dst]=src;return;}
    const half=width/2;
    for(const side of [0,1]){
      const port=ask("route",Number(choice===1),Number(choice===2),side);
      const lane=cut.depth===depth?side:[null,0,1,1,0][port];
      if(lane!==null)order(dst+side*half,src+lane*half,half,depth+1);
    }
  }
  if(choice===1||choice===2){
    routes[n/2]=n/2;
    for(const side of [0,1]){
      const port=ask("route",Number(choice===1),Number(choice===2),side);
      const lane=cut.depth===0?side:[null,0,1,1,0][port];
      if(lane!==null)order(side*(n/2+1),lane*(n/2+1),n/2,1);
    }
  }
  return {choice,routes,levels};
}

export function draw(ask,rows,plan,span,cut={}) {
  return rows.map(row=>{
    let ink=row.map((_,i)=>ask("mark",row[plan.routes[i]]??0)===1?1:0);
    while(ink.length<span+1){
      const next=[ink[0]];
      for(let i=1;i<ink.length;i++){
        const bit=ask(cut.bridge?"bridge":"join",ink[i-1],ink[i]);
        next.push(bit===1?1:0,ink[i]);
      }
      ink=next;
    }
    return ink;
  });
}

export function run({board,memory,frames,cut={}}) {
  const ask=organs(board,memory,cut);
  return frames.map(frame=>{
    const plan=anatomy(ask,frame,cut);
    return {plan,ink:draw(ask,frame.rows,plan,frame.span,cut)};
  });
}
