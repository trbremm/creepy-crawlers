const units = 8, head = units*4, gate = head+units+1, size = gate+2;
const sigmoid = x => 1/(1+Math.exp(-x));
// One trainable update gate and a tanh network per socket. Both sockets share
// all coefficients. The current-only control uses the same update with zero
// previous state; no distances or similarity features are supplied.
function step(w,key,cue,previous) {
  const present=Number(cue!==null), value=cue??0;
  let proposal=w[head+units];
  const hidden=[];
  for(let i=0;i<units;i++) {
    const a=4*i;
    const u=Math.tanh(w[a]*key+w[a+1]*value+w[a+2]*present+w[a+3]);
    hidden.push(u); proposal+=u*w[head+i];
  }
  const update=sigmoid(w[gate]+w[gate+1]*present);
  return {state:previous+update*(proposal-previous),previous,hidden,update,proposal,value,present};
}

// Full-reach depth-one layout from ribbon/tree/geom.py: both child centers are
// tanh(ell/2) from the origin. Each emitter sits at its child's center. Use
// the trained distance filter, gate and receiver. Soft cue matches replace
// the downward school's mutually exclusive externally supplied address bits.
export function makeSockets(w) {
  const r = Math.tanh(0.5);
  const chord = 2*r*Math.sin(0.7);
  const crossDistance = 2*Math.asinh(chord/(1-r*r));
  const links = [0,crossDistance].map(d => sigmoid(32*(w.radius-d)));
  return match => {
    const emit = match.map(m => sigmoid(w.gate[0]+w.gate[1]+w.gate[2]*m));
    return emit.map((e,i) => sigmoid(w.read_bias+w.read_gain*(e*links[0]+emit[1-i]*links[1])));
  };
}

export { units, head, gate, size, sigmoid, step };
