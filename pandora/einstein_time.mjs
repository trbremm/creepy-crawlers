import {develop} from '../volumes/chomsky.mjs';

// Each motor feeds the next pulse. No teacher or transition table in the exam.
export function run({board, saved, histories, disconnect=false}) {
  const pupil=develop(board,saved);
  return histories.map(events=>{
    let state=0;
    return events.map(token=>{
      state=pupil.respond(disconnect ? 0 : state,token);
      return state;
    });
  });
}
