import {develop} from './escher.mjs';

// Two pen tips and nine colour channels share Escher's retina and hand.
// Fixed retinotopic contacts. No glyph library and no behaviour labels.
export function ink(board,cut={}){
  const weights=board.motors.map(i=>Array.from({length:26},(_,j)=>+(i===j)));
  const hand=develop(board,{version:1,seed:board.gene.seed,lessons:0,weights});
  const unit=x=>Math.max(0,Math.min(1,x));
  // Calibrate each tip with a full pressure sheet. The two meshes
  // together amplify uniform input by about 6.36 on this genome.
  const scale=hand.look(Array(25).fill(1)).loads;
  const byte=x=>Math.round(255*unit(x));
  const point=x=>Math.round(7*unit(x));
  return (angle,moving,feedback,trace,memory)=>{
    const [ax,ay,az,gx,gy,gz]=trace.integral;
    const activity=Math.tanh(Math.hypot(ax,ay,az)*2);
    const spin=Math.tanh(Math.hypot(gx,gy,gz)/45);
    const novelty=1/(1+trace.visits);
    const signal=[
      activity, moving?1:spin, .16+.65*novelty,
      spin, memory.last===true?.65:.08, .12+.83*activity+.3*feedback.doubt,
      .5+.5*Math.cos(angle),.5+.5*Math.sin(angle),
      .5+.5*Math.tanh(3*feedback.axial),.5+.5*Math.tanh(3*feedback.lateral),
      .1+spin,.18+activity,.3+trace.doubt+(moving?.65:0)
    ].map(unit);
    const pixels=signal.concat(Array(25-signal.length).fill(0));
    const loads=hand.look(pixels,{muteMotor:cut.dark}).loads.map((x,i)=>x/scale[i]);
    return {rgb:loads.slice(0,6).map(byte),line:loads.slice(6,10).map(point),
            color:loads.slice(10).map(byte)};
  };
}
