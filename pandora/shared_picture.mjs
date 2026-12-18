import net from 'node:net';
import {readFileSync} from 'node:fs';
import {develop} from '../volumes/shared_picture.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error("offline")};
const {board,op,items,saved,mode,exchange,split}=JSON.parse(readFileSync(0,'utf8'));
if(!["live","axial","direct"].includes(mode))throw Error("unknown mode");
const growing=board.gene.format==="developing-picture-v1";
const pupil=growing ? (await import("../volumes/development.mjs")).germinate(board,saved,mode)
                    : develop(board,saved,mode);
if(exchange)pupil.exchange(0,1);
const before=JSON.stringify(pupil.save());
let result;
if(op==="school"){
  pupil.practice(items);
  result=pupil.save();
}else if(op==="life" && growing){
  result=items.map(experience=>pupil.practice(experience));
  result={events:result,saved:pupil.save()};
}else if(op==="interrupt" && board.gene.format==="folded-picture-v1"){
  result=items.map(({rows,ports})=>{
    pupil.interrupt(rows);
    return pupil.draw(ports,false);
  });
}else if(op==="draw"){
  result=items.map(ports=>pupil.draw(ports,split));
}else if(op==="describe"){
  result=items.map(rgb=>pupil.describe(rgb,split));
}else throw Error("unknown port");
if(attempts || (!["life","school"].includes(op) && before!==JSON.stringify(pupil.save())))throw Error("isolation failed");
process.stdout.write(JSON.stringify(result));
