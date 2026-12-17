import {develop} from '../volumes/chomsky.mjs';

export function run({board, saved, lessons=[], freeze=false, exam=[], probe, scenes, cut}) {
  const pupil=develop(board,saved);
  const choices=lessons.map(([x,y,target])=>
    pupil.practice(x,y,a=>a===target ? 1 : -1,freeze));
  const actions=exam.map(([x,y])=>pupil.respond(x,y));
  const fields=probe && probe.inputs.map(([x,y])=>pupil.probe(x,y,probe.cut));
  const plans=scenes?.map(cells=>pupil.illustrate(cells,cut));
  return {state:pupil.save(), choices, actions, fields, plans};
}
