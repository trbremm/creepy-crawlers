import {readFileSync} from 'node:fs';
import {create} from '../volumes/bolt-value.mjs';

export function createController(){
  const {board,experience}=JSON.parse(readFileSync(process.env.CHRONOS_TRIAL,'utf8'));
  const organ=create(board,experience);
  const controller=sample=>organ.step(sample);
  controller.traceMind=true;
  return controller;
}
