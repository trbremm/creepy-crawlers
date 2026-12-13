'use strict';
const axes = Array.from({length:12},(_,i)=>[Math.cos(i*Math.PI/6),Math.sin(i*Math.PI/6)]);
function reader({local:[a,b],gate}) {
  let bearing = [0,0];
  return (past,now)=>{
    let x=0,y=0;
    for(let i=0;i<12;i++){
      const d=Math.abs(now[i]-past[i]), w=d*(a+b*d);
      x+=axes[i][0]*w;
      y+=axes[i][1]*w;
    }
    const length=Math.hypot(x,y);
    if(length>gate) bearing=[x/length,y/length];
    return bearing;
  };
}
function sensor(weights,detect=require('../retina/p1.cjs')) {
  return ({makeCadence})=>{
    const locate=reader(weights), read=makeCadence();
    let past=null;
    return (ring,dt)=>{
      const level=read({pulse:past!==null && detect(past,ring),dt});
      const arrow=past ? locate(past,ring) : [0,0];
      past=ring.slice();
      return arrow.map(v=>level*v);
    };
  };
}
module.exports={reader,sensor};
