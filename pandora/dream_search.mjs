import {grow} from '../volumes/dream_search.mjs';
export function run({board,saved,rooms,budget,cut,replay,start=0}){
  const pupil=grow(board,saved,cut), log=[];
  for(let t=start;t<budget;t++){
    const action=replay?replay[t]:pupil.choose(budget-t);
    if(!action)break;
    const {i,keys}=action;
    if(new Set(keys).size!==keys.length||keys.some(x=>x<0||x>=5))throw Error('bad hand');
    const value=Number(rooms[i][keys.length-2]);
    log.push({i,keys,drive:action.drive,value,...pupil.learn(action,value)});
  }
  return {log,saved:pupil.save()};
}
