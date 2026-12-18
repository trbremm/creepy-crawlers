// Evaluate a freshly fitted model. The worker has no teacher or expected answers.
require('../playground/highlife/brain.js');
const {model, patches, board} = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const brain = HighBrain.create(null,model);
const severed = HighBrain.create(null,{...model,nodes:model.nodes.map(c=>({...c,inputs:[]}))});
const read = patches.map(b=>brain.predict(b));
const cut = patches.map(b=>brain.predict(b,true));
const sever = patches.map(b=>severed.predict(b));
let grid=board;
const steps=[];
for(let t=0;t<24;t++){
  grid=grid.map((row,y)=>row.map((_,x)=>{
    const bits=[];
    for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)
      bits.push(grid[(y+i+grid.length)%grid.length][(x+j+row.length)%row.length]);
    return brain.predict(bits);
  }));
  steps.push(grid);
}
console.log(JSON.stringify({read,cut,sever,steps}));
