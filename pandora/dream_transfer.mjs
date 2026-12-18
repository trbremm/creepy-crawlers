import {grow} from '../volumes/dream_search.mjs';
import {run as visit} from './dream_search.mjs';

// Each room resets. Only carry experience of the pupil's actual interventions.
export function run({board,saved,episodes,cut}){
  const learner=grow(board,saved);
  const logs=[];
  for(const rooms of episodes){
    const trial=visit({board,saved:learner.save(),rooms,budget:6,cut});
    logs.push(trial.log);
    learner.school(trial.saved.traces);
  }
  return {saved:learner.save(),logs};
}
