import {develop} from '../volumes/escher_marks.mjs';

export function run({board,saved,lessons=[],freeze=false,requests=[],cut={}}) {
  const brain=develop(board,saved);
  const responses=lessons.map(row=>brain.teach(row,freeze));
  const marks=requests.map(command=>brain.perform(command,cut));
  return {state:brain.save(),responses,marks};
}
