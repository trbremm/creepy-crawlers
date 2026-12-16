'use strict';
const step = Math.PI/6;
const wrap = a => Math.atan2(Math.sin(a),Math.cos(a));
function moment(v) {
  let x=0,y=0;
  for(let i=0;i<12;i++) { const w=Math.max(0,v[i]); x+=w*Math.cos(i*step); y+=w*Math.sin(i*step); }
  return Math.atan2(y,x);
}
function light(p,i) {
  const d=wrap(i*step-p.a);
  return p.h*Math.exp(-0.5*(d/p.s)**2);
}
function refine(p,q,v) {
  let xx=0.00001,xy=0,yy=0.00001,xr=0,yr=0;
  for(let i=0;i<12;i++) {
    const z=wrap(i*step-p.a)/p.s, b=light(p,i);
    const r=v[i]-b-(q?light(q,i):0);
    const x=b*z/p.s,y=x*z;
    xx+=x*x;xy+=x*y;yy+=y*y;xr+=x*r;yr+=y*r;
  }
  const det=xx*yy-xy*xy;
  p.a=wrap(p.a+Math.max(-0.06,Math.min(0.06,(yy*xr-xy*yr)/det)));
  p.s=Math.max(step/2,Math.min(0.55,p.s+Math.max(-0.02,Math.min(0.02,(xx*yr-xy*xr)/det))));
}
module.exports = ({makeCadence}) => {
  const read=makeCadence();
  let prev=null,target=null,bg=null,peak=0;
  return (ring,dt) => {
    const v=Array.from(ring,x=>x-0.05);
    const diff=v.map((x,i)=>prev?x-prev[i]:0);
    const change=diff.reduce((a,b)=>a+b,0);
    const rise=change>0.08, fall=change< -0.08;
    const evidence=read({pulse:rise,dt});
    if(rise||fall) {
      const edge=diff.map(x=>Math.max(0,rise?x:-x));
      const a=moment(edge);
      if(!target) {
        const s=0.27;
        let num=0,den=0;
        for(let i=0;i<12;i++) { const b=light({a,s,h:1},i);num+=edge[i]*b;den+=b*b; }
        peak=num/den/0.75;
        const rest=v.map((x,i)=>x-edge[i]*(rise?4:1)/3);
        if(rest.reduce((u,w)=>u+w,0)>0.3) bg={a:moment(rest),s,h:0.6};
        target={a,s,h:peak};
      }
      target.a=a;
      target.h=rise?peak:peak/4;
    }
    prev=v;
    if(!target) return [0,0];
    for(let k=0;k<4;k++) {
      if(bg) refine(bg,target,v);
      refine(target,bg,v);
    }
    return [evidence*Math.cos(target.a),evidence*Math.sin(target.a)];
  };
};

