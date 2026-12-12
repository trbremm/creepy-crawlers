'use strict';
module.exports = () => {
  const step = Math.PI / 6;
  const dirs = Array.from({length:12}, (_,i) => [Math.cos(i*step), Math.sin(i*step)]);
  let prev, angle = 0, age = Infinity;
  return (ring,dt) => {
    age += dt;
    if (prev) {
      let x=0, y=0, sum=0, mass=0, cross=0, energy=0;
      for (let i=0;i<12;i++) {
        const d = ring[i]-prev[i];
        x += d*dirs[i][0]; y += d*dirs[i][1];
        sum += d; mass += Math.abs(d);
        const slope = (prev[(i+11)%12]-prev[(i+1)%12])/(2*step);
        cross += d*slope; energy += slope*slope;
      }
      // A pulse changes most affected columns in the same direction.
      if (Math.abs(sum)>0.025 && Math.abs(sum)>0.7*mass && Math.hypot(x,y)>0.02) {
        angle = Math.atan2(y*Math.sign(sum),x*Math.sign(sum));
        age = 0;
      } else if (age<0.2 && energy>1e-6) {
        // Estimate ring rotation between pulses from brightness gradients.
        const shift = 1.7*cross/energy;
        angle += Math.max(-30*dt, Math.min(30*dt, shift));
      }
    }
    prev = ring.slice();
    return age<0.2 ? [Math.cos(angle),Math.sin(angle)] : [0,0];
  };
};

