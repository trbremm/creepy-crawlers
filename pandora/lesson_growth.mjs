import {readFileSync} from "node:fs";
import {grow} from "../volumes/lesson_growth.mjs";
const {mesh,arms}=JSON.parse(readFileSync(0,"utf8"));
const results=arms.map(({arm,saved,practice,exam})=>{
  const v=grow(mesh,arm,saved);
  for(const [scene,port,outcome] of practice){
    v.predict(scene,port,arm==="cut");
    v.reveal(outcome);
  }
  const probe=cut=>exam.map(([scene,port])=>v.predict(scene,port,cut));
  const tests=probe(arm==="cut");
  const distinct=k=>new Set(tests.map(t=>JSON.stringify(t[k]))).size;
  return {state:v.save(),loads:tests.map(t=>t.loads),picks:tests.map(t=>t.pick),
          ablated:probe(true).map(t=>t.pick),family:distinct("wave"),direct:distinct("pulse")};
});
console.log(JSON.stringify(results));
