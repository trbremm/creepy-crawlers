// Two live Escher organs. Neither receives a destination or a world identifier.
import {develop} from './escher.mjs';

export function grow(board, saved) {
  const ear=develop(board,saved?.ear,board.sensory), feet=develop(board,saved?.feet);
  function school({pairs,stars,matches=[]}) {
    for(const [x,y] of pairs) ear.practice(x,y,false);
    // Freeze the graph teacher's responses before any cross-view update.
    const paired=matches.map(([g,x])=>[x,ear.look(g).action]);
    for(const [x,y] of paired) ear.practice(x,y,false);
    for(const [x,y] of stars) feet.practice(x,y,false);
  }
  function step(links,cut) {
    const x=Array(25).fill(0);
    for(const [slot,signal] of links) {
      const d=ear.look(signal,{split:cut==='ear'}).action;
      if(d<2 && cut!=='bridge') x[2*slot+d]=1;
    }
    return feet.look(x,{split:cut==='feet'}).action;
  }
  return {school,step,probe:x=>({...ear.look(x),volume:ear.displacement()}),save:()=>({ear:ear.save(),feet:feet.save()})};
}
