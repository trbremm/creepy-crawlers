// Batch of independent sleepers. No exam items, history tape, names or outcomes.
import {readFileSync} from "node:fs";
import net from "node:net";
import {develop} from "../volumes/genesis.mjs";
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("Offline")};
const jobs=JSON.parse(readFileSync(0,"utf8"));
const results=jobs.map(({board,saved,arm,length})=>{
  const brain=develop(board.mesh,saved.contacts);
  const state={last:saved.last,rng:saved.rng};
  const trace=Array.from({length},()=>brain.sleep(state,board,arm));
  return {trace,saved:{...state,contacts:brain.save()}};
});
process.stdout.write(JSON.stringify(results));
