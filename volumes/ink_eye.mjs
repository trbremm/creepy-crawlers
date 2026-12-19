// Adapted from Seebug ac4356fb9, open and returnView. The prior here
// is nib contact. Four means press again, five advance, six put pen down.
import {develop} from './cajal_stop.mjs';
import {sketch} from './sketch.mjs';
import {develop as retina} from './escher.mjs';

// Same five samples, now spread over five sensory strips.
function packet(patch){
  return Array.from({length:25},(_,j)=>patch[j%5]);
}

export function school(organ,examples){
  const lens=retina(organ);
  for(const [patch,label] of examples)lens.practice(packet(patch),label);
  return lens.save();
}

export function artist(board,hand,saved,focus){
  const {gene:g}=board,eye=develop(board.pupil,saved),pen=sketch(board.pen,hand);
  const lens=board.fovea?retina(board.fovea,focus):null;
  const {limit,k}=pen.intention();
  const reports=[4,5,6];
  const expected=Array(432).fill(0);
  let count=0;
  return {
    stroke(goal){
      if(count>=limit)return null;
      const m=pen.move(goal,expected,{},k);
      if(m){
        // Efference copy of the intended motor, never the physical sheet.
        for(let j=0;j<5;j++){
          const i=m.i+j*(m.dx+24*m.dy);
          expected[i]=Math.min(1,expected[i]+m.pressure);
        }
        count++;
      }
      return m;
    },
    open(contact,first,fee,teach,mode){
      eye.inspect([0,1+contact,1+first,fee*g.fee_scale]);
      return eye.choose(mode==="always"?[0]:mode==="never"?reports:[0,...reports],teach).action;
    },
    see(patch,fee,teach,mode){
      const signal=lens?lens.look(packet(patch)).action:.5+.5*Math.tanh(g.contrast*(Math.max(...patch)-.4));
      eye.sense(signal,fee,{deaf:mode==="cut"});
      return eye.choose(reports,teach).action;
    },
    finish(payment,teach){eye.finish(payment,teach);},
    save(){return eye.save();}
  };
}
