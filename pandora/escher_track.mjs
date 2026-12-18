import net from 'node:net';
import {readFileSync} from 'node:fs';
import {track} from '../volumes/escher_track.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline')};
const {board,picture,saved,clips,learn,cut}=JSON.parse(readFileSync(0,'utf8'));
const pupil=track(board,picture,saved,cut);
const before=JSON.stringify(pupil.save().motion);
const result=[];
for(const data of clips){
  const rgb=Array.from(Buffer.from(data,'base64'));
  result.push(cut.paired?pupil.difference(rgb):pupil.step(rgb,learn));
}
const state=pupil.save();
if(attempts || (!learn && before!==JSON.stringify(state.motion)))throw Error('Isolation failed');
process.stdout.write(JSON.stringify({state,result}));
