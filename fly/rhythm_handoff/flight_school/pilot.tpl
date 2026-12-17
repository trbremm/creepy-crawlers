const motor = volume.create(null, {nodes:colony.nodes,owners:colony.owners});
const heads = /*HEADS*/null;
function traceMotor(p, cue, flow, height, memory, cut=false) {
  // Common small-signal units for all analog inputs. No direct sensory readout.
  const analog = [...cue, ...flow, height, 1, ...memory];
  return motor.trace([p,...analog.map(x=>x/256)],cut).history.subarray(32);
}
function makePilot(read=urge, cut=false) {
  const memory = [0,0];
  return input => {
    const {cue,flow,height,dt} = input;
    const history = traceMotor(read(input),cue,flow,height,memory,cut);
    const out = heads.map(weights=>{
      let value=0;
      for(let i=0;i<history.length;i++) value+=history[i]*weights[i];
      return value;
    });
    for(let i=0;i<memory.length;i++)
      memory[i]=Math.max(-.2,Math.min(.2,memory[i]+out[i+3]*dt));
    return out.slice(0,3).map(x=>Math.max(-1,Math.min(1,x)));
  };
}
module.exports = makePilot;
module.exports.urge = urge;
