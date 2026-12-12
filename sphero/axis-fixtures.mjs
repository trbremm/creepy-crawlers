import {run} from './energy-pace-fixtures.mjs';
import {makePace} from '../docs/bolt/recall/energy-pace.js';
import model from '../docs/bolt/recall/energy-pace-weights.js';
const pace = makePace(model.trials.find(t => t.seed === model.selected).weights);
export const trial = (fixture, axis) => run(fixture,true,pace,12,axis);
export const ring = (radius, seed, offset=0) => Array.from({length:12}, (_,i) => {
  const angle = (i*30+offset)*Math.PI/180;
  return {seed, course:[[0.5+radius*Math.sin(angle),1.18-radius*Math.cos(angle)]]};
});
