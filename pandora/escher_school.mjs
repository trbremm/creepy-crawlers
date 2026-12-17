import {develop} from '../volumes/chomsky.mjs';

export function run({board, saved, lessons=[], freeze=false, exam=[], probe}) {
  const pupil=develop(board,saved);
  const choices=lessons.map(([x,y,target])=>
    pupil.practice(x,y,a=>a===target ? 1 : -1,freeze));
  const actions=exam.map(([x,y])=>pupil.respond(x,y));
  const fields=probe && probe.inputs.map(([x,y])=>pupil.probe(x,y,probe.cut));
  return {state:pupil.save(), choices, actions, fields};
}
