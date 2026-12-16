'use strict';
// Run with node volumes/hive_ca/play.cjs. No labels or reference rules.
const {features}=require('./grow.cjs');
const {predict}=require('./read.cjs');
const games=require('./brains.json');
const terminal=require('node:readline').createInterface({input:process.stdin,output:process.stdout});
let rule='highlife',seed=29,tick=0,grid,table;
const size=17;
function mount(){
  const {brain}=games.find(x=>x.rule===rule && x.seed===seed);
  table=features(brain.g).map(row=>predict(brain.weights,row));
}
function reset(){
  tick=0;
  grid=Array.from({length:size},()=>Array(size).fill(0));
  for (const y of [7,9]) for (const x of [7,8,9]) grid[y][x]=1;
}
function advance(){
  grid=grid.map((row,y)=>row.map((c,x)=>{
    let n=0;
    for(const dy of [-1,0,1]) for(const dx of [-1,0,1])
      if(dx||dy)n+=grid[(y+dy+size)%size][(x+dx+size)%size];
    return table[9*c+n];
  }));
  tick++;
}
function draw(){
  console.log('\n'+rule+'  seed '+seed+'  turn '+tick+'  centre '+grid[8][8]);
  console.log('   '+Array.from({length:size},(_,i)=>i%10).join(' '));
  grid.forEach((row,y)=>console.log(String(y).padStart(2)+' '+row.map(c=>c?'O':'.').join(' ')));
  terminal.prompt();
}
mount(); reset();
terminal.setPrompt('Enter steps | x y flips | life/highlife | 11/29/47 | reset | q > ');
draw();
terminal.on('line',line=>{
  const s=line.trim().toLowerCase();
  if(s==='q') return terminal.close();
  if(!s) advance();
  else if(s==='reset') reset();
  else if(['life','highlife'].includes(s)){rule=s;mount();}
  else if(['11','29','47'].includes(s)){seed=Number(s);mount();}
  else if(/^\d+\s+\d+$/.test(s)){
    const [x,y]=s.split(/\s+/).map(Number);
    if(x<size && y<size) grid[y][x]^=1;
  }
  draw();
});

