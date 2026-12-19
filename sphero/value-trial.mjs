import {readFileSync} from 'node:fs';
import {create} from '../volumes/bolt-value.mjs';

import {pair} from '../volumes/hemispheres.mjs';

export function createController(){
  const {board,experience,practice,transfer}=JSON.parse(readFileSync(process.env.CHRONOS_TRIAL,'utf8'));
  const options={rebid:true,offset:true,reverse:true,express:true};
  let organ=board.cord?pair(board,practice,options):create(board,experience);
  if(transfer){
    const state=organ.save();
    for(const brain of state.brains)brain.ears.transfer=structuredClone(transfer);
    organ=pair(board,practice,options,state);
  }
  const controller=sample=>organ.step(sample);
  controller.traceMind=true;
  return controller;
}
