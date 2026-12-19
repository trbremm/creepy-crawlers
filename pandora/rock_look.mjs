import {develop} from '../volumes/cajal_stop.mjs';

// The instrument has only the five-tone observed view. Each socket
// measures a difference across a patch, or the sum of all three.
export function look(board,saved,paper,points,cut={}){
  const pupil=develop(board,saved),free=[0,1,2,3],reports=[4,5,6,7,8,9,10,11];
  const probes=[];
  function read(j){
    const i=points[cut.swap&&j<2?1-j:j];
    return .5+(paper[i-1]-paper[i+1])/8;
  }
  for(;;){
    const allowed=cut.outline?reports:[...free,...reports];
    const {action}=pupil.choose(allowed,false,cut);
    if(action>=4){
      pupil.finish(0,false);
      return {probes,report:action-4};
    }
    const value=action===3?read(0)+read(1)+read(2):read(action);
    probes.push([action,value]);
    free.splice(free.indexOf(action),1);
    pupil.sense(value,.12,cut);
  }
}

export function run({board,saved,views,points,cut}){
  return views.map(paper=>look(board,saved,paper,points,cut));
}
