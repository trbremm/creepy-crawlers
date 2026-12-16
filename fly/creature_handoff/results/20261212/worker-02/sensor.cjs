'use strict';
const step = Math.PI/6;
const angles = Array.from({length:12},(_,i)=>i*step);
const wrap = a => Math.atan2(Math.sin(a),Math.cos(a));
function tracker() {
  let prev = null, bearing = 0, age = Infinity;
  return (ring,dt) => {
    age += dt;
    if (prev) {
      let sum=0, x=0, y=0;
      for (let i=0;i<12;i++) {
        const d=ring[i]-prev[i];
        sum+=d; x+=d*Math.cos(angles[i]); y+=d*Math.sin(angles[i]);
      }
      if (Math.abs(sum)>0.055 && Math.hypot(x,y)>0.045) {
        const sign=Math.sign(sum);
        bearing=Math.atan2(sign*y,sign*x);
        age=0;
      } else if (age<0.24) {
        // Fit a small translation to the brightness change around the last pulse.
        let num=0, den=0;
        for (let i=0;i<12;i++) {
          const a=wrap(angles[i]-bearing);
          const w=Math.exp(-0.5*(a/0.49)**2);
          const slope=(prev[(i+11)%12]-prev[(i+1)%12])/(2*step);
          num+=w*slope*(ring[i]-prev[i]);
          den+=w*slope*slope;
        }
        bearing=wrap(bearing+Math.max(-0.06,Math.min(0.06,num/(den+1e-6))));
      }
    }
    prev=Array.from(ring);
    return age<0.24 ? [Math.cos(bearing),Math.sin(bearing)] : [0,0];
  };
}
module.exports = () => tracker();

