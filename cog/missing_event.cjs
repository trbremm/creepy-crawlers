'use strict';
// Handwritten one-window observer. Arm just after a trusted edge.
// The frozen reader supplies phase evidence. The school supplies the bounds.
function expected(reader) {
  const short = reader.ask(60), long = reader.ask(140);
  if (short >= .8 && long <= .2) return [48,83];
  if (long >= .8 && short <= .2) return [113,158];
  return null;
}

function watch(window) {
  let age = 0, blind = false, verdict = null, received = null;
  const [lo,hi] = window || [Infinity,Infinity];
  return function tick(pulse, valid) {
    age++;
    // Read the previous tick's closure before consuming a possibly late edge.
    const active = received === null && verdict !== null;
    const before = !window ? 'unknown' : (active ? verdict : 'pending');
    if (age >= lo && age <= hi && !valid) blind = true;
    if (age >= lo && valid && pulse && received === null) received = age;
    if (age === hi && received === null)
      verdict = blind ? 'unknown' : 'missed';
    // Pending with armed=false is idle. A new expectation needs a new watch.
    const armed = !!window && received === null;
    return {age, before, state: armed || !window ? before : 'pending',
            armed, verdict, received};
  };
}
module.exports = {expected,watch};
