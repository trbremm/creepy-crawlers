// No text, relationship table, seed, task name or exam answer enters the worker.
import {readFileSync} from "node:fs";
import {develop} from "../volumes/genesis.mjs";
const {mesh,jobs}=JSON.parse(readFileSync(0,"utf8"));
const scene=cue=>({cue,start:0,direction:1});
console.log(JSON.stringify(jobs.map(({initial,practice,exam,cut})=>{
  const pupil=develop(mesh,initial);
  for(const [cue,retina] of practice){
    pupil.predict(scene(cue),{cut});
    pupil.reveal(retina);
  }
  const state=pupil.save();
  return {state,answers:exam.map(cue=>pupil.predict(scene(cue),{cut}).pick)};
})));
