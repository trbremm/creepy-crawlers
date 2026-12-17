import {develop} from '../volumes/chomsky.mjs';

export function run({board,saved,lessons,tool,exam,cut={},freeze=false,auction}) {
  const pupil=develop(board,saved);
  if (auction) {
    // Separate task port, beyond the 30 states of the original parser.
    // The evaluator grades the chosen proposal only. No ranking is supplied.
    const bids=[];
    for (let i=0;i<auction.rounds;i++)
      bids.push(pupil.practice(31,15,a=>auction.rewards[a]??-1,freeze));
    const choice=auction.rounds ? pupil.practice(31,15,()=>0,true) : pupil.select(31,15,cut);
    return {state:pupil.save(),bids,choice};
  }
  if (lessons) {
    const choices=lessons.map(([state,token,answer])=>
      pupil.practice(state,token,a=>a===answer?1:-1,freeze));
    return {state:pupil.save(),choices};
  }
  if (!tool || !exam) throw Error('missing grammar instrument');
  const results=exam.map(input=>pupil.parse(input,tool,cut));
  return {state:pupil.save(),results};
}
