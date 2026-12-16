const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));

// Align two traversals by their endpoints. Subtracting each endpoint's
// heading lets the strip compare bends despite a constant compass offset.
export function evidence(survey,walk,distance,turn){
  const n=walk.length,mean=[0,0,0,0,0];
  for(let i=0;i<n;i++){
    const s=survey[i],w=walk[i];
    const bend=wrap(s.yaw-survey[n-1].yaw-w.yaw+walk[n-1].yaw);
    const step=s.step-w.step;
    const lux=s.lux-w.lux;
    const row=[Math.abs(step)*100,Math.abs(bend)*10,Math.abs(lux)/5,step*100,lux/5];
    for(let k=0;k<mean.length;k++)mean[k]+=row[k]/n;
  }
  return [...mean,distance*2,Math.abs(turn)*3];
}

export function trust(x,weights){
  for(let layer=0;layer<weights.length;layer+=2){
    x=weights[layer].map((row,i)=>{
      let sum=weights[layer+1][i];
      for(let j=0;j<row.length;j++)sum+=row[j]*x[j];
      return layer+2===weights.length?sum:Math.max(0,sum);
    });
  }
  const sigmoid=v=>1/(1+Math.exp(-v));
  return {use:x[0]>0,position:sigmoid(x[1]),heading:sigmoid(x[2])};
}
