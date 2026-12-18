import {develop} from '../volumes/chomsky.mjs';

export function run({board,saved,lessons,tool,exam,cut={},freeze=false}) {
  const pupil=develop(board,saved);
  if (lessons) {
    const choices=lessons.map(([state,token,answer])=>
      pupil.practice(state,token,a=>a===answer?1:-1,freeze));
    return {state:pupil.save(),choices};
  }
  if (tool?.format==='escher-clauses-v1' && exam)
    return {state:pupil.save(),results:exam.map(input=>pupil.clauses(input,cut))};
  if (!tool || !exam) throw Error('missing grammar instrument');
  const results=exam.map(input=>pupil.parse(input,tool,cut));
  return {state:pupil.save(),results};
}
