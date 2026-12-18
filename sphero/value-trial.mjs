import {readFileSync} from 'node:fs';
import {create} from '../volumes/bolt-value.mjs';

import {pair} from '../volumes/hemispheres.mjs';

export function createController(){
  const {board,experience,practice}=JSON.parse(readFileSync(process.env.CHRONOS_TRIAL,'utf8'));
  const organ=board.cord?pair(board,practice,{rebid:true,offset:true,reverse:true,express:true}):create(board,experience);
  const controller=sample=>organ.step(sample);
  controller.traceMind=true;
  return controller;
}
