import {createInterface} from "node:readline";
import net from "node:net";
import {develop} from "../volumes/genesis.mjs";
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("Offline")};
let mesh,brain,pending=false,steps=0;
function handle({op,value,option}){
  if(pending&&op!=="reveal")throw Error("Waiting for outcome");
  switch(op){
  case "grow":
    mesh=value; brain=develop(mesh);return brain.save();
  case "restore":
    brain=develop(mesh,value);return true;
  case "state":
    return brain.save();
  case "predict":
    pending=true;steps++;return brain.predict(value);
  case "reveal":
    brain.reveal(value,option);pending=false;return true;
  case "exam":{
    const fixed=brain.save();
    // Fresh impulse fields and the identical plastic checkpoint for each item.
    return value.map(event=>{steps++;return develop(mesh,fixed).predict(event,option??{});});
  }
  case "bill":
    return {steps,peakKiB:process.resourceUsage().maxRSS};
  default:throw Error("Unknown instrument");
  }
}
for await(const line of createInterface({input:process.stdin})){
  process.stdout.write(JSON.stringify(handle(JSON.parse(line)))+"\n");
}
