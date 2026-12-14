/** Direct BOLT worker. No device I/O, arming or transport in this module. */
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import * as engine from '../volumes/engine.mjs';
import {createBrain} from './brain.mjs';

export function createController(){
  const path=process.env.BOLT_ROBOT_ARTIFACT;
  if(!path) throw Error('Select the exported brain with BOLT_ROBOT_ARTIFACT');
  const board=JSON.parse(readFileSync(path,'utf8'));
  if(createHash('sha256').update(JSON.stringify(board.payload)).digest('hex')!==board.sha256)
    throw Error('Board checksum mismatch');
  return createBrain(board,engine);
}
