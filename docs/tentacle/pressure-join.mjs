// Pressure is power. The direct path hears the local amplitude. A second
// path rotates once with position and once at the oriented join. Use
// exact quarter turns so a cancelling pair stays silent at zero load.
export function receivePressure(pressure, site, peak, orientation=1) {
  let winner=peak, power=pressure[site];
  for (const offset of [-1,1]) {
    const k=site+offset;
    if (k<0 || k>=pressure.length) continue;
    const x=Math.sqrt(pressure[k]);
    const y=offset*x;               // spatial quarter turn of (x,0)
    const received=x+orientation*y; // rotate (0,y) back into the direct path
    const local=received*received;
    if (local>power) {power=local;winner=k;}
  }
  return winner;
}
