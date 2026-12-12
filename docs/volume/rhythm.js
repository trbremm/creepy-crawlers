// One clock tick per call. dt in seconds. No interval thresholds or reset timer.
function rhythmReader(p, offsets) {
  const {exp} = Math;
  const sigmoid = z => 1 / (1 + exp(-z));
  const mean = (a, f) => a.reduce((s, v) => s + f(v), 0) / a.length;
  const [ear, sites] = offsets || [[[0],[0]], [[[0,0,0]],[[0,0,0]]]];
  let age = Infinity, drive = 0, pair = [0,0];
  const history = [0,0,0];
  return ({pulse, dt}) => {
    if (!Number.isFinite(dt) || dt < 0) throw RangeError('Expected elapsed seconds');
    age += 10 * dt;
    if (pulse) {
      pair = p.ear.map((c,i) => sigmoid(p.floor + exp(p.gain) *
        mean(ear[i], j => exp(-.5 * ((age-c-j)/exp(p.width))**2))));
      history.unshift(pair[0]-pair[1]);
      history.pop();
      drive = exp(p.power) * mean([0,1], i => mean(sites[i], offset => {
        const d2 = history.reduce((s,x,k) => s + (x-p.sites[i][k]-offset[k])**2, 0);
        return exp(-.5*d2/exp(2*p.radius));
      }));
      age = 0;
    }
    const fade = exp(-.5 * (age / exp(p.tau))**2);
    return {alternating:sigmoid(p.rest + drive*fade), short:pair[0]*fade,
            long:pair[1]*fade, position:history.slice()};
  };
}
if (typeof module !== 'undefined') module.exports = rhythmReader;
