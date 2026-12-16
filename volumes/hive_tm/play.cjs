'use strict';
// Interactive lab. No teacher, transition table or training dependencies.
const {brains}=require('./brains.json');
const {hatch}=require('./hatch.cjs');
const {create,step}=require('./tape.cjs');
const rl=require('node:readline').createInterface({input:process.stdin,output:process.stdout});
let custom, b=brains[0], cut=false, program='counter', start='0111', m, ctl;
function connect(){
  const brain=program==='custom'?require('./program.cjs').basis(b.g).compile(custom):
    {...b,weights:program==='counter'?b.weights:b.alternate};
  ctl=hatch(brain,{cross:cut});
}
function reset(){
  m=create(program==='counter'?start:'0');
  if(program==='four') m.tape.clear();
  connect();
}
const symbol=x=>'01.'[x];
function show(){
  const names=program==='counter'?['carry','return','halt']:['A','B','halt'];
  const read=m.tape.get(m.head)??2;
  const [w,d,q]=ctl(m.state,read);
  const left=Math.max(m.head-12,Math.min(-3,m.head-4));
  const tape=Array.from({length:21},(_,i)=>symbol(m.tape.get(left+i)??2)).join(' ');
  console.log('\n'+program+'   seed '+b.seed+'   '+(cut?'groups separated':'groups connected')+'   tick '+m.ticks);
  console.log(tape+'\n'+'  '.repeat(m.head-left)+'^');
  console.log('Head '+m.head+'   '+names[m.state]+'   read '+symbol(read)+
    (m.state===2?'   HALTED':'   next: write '+symbol(w)+' / '+['left','stay','right'][d]+' / '+names[q]));
}
function advance(n){
  for(let i=0;i<n && m.state!==2;i++) step(m,ctl);
}
console.log('A dot is blank. Enter steps once. run [ticks] stops at halt or the limit (default 200).');
console.log('load + nine triples   bits 0111   four   reset   flip   cut   join   seed 11/29/47   q');
reset();show();rl.setPrompt('> ');rl.prompt();
rl.on('line',line=>{
  const s=line.trim().toLowerCase();
  if(s==='q') return rl.close();
  if(s==='') advance(1);
  else if(/^run( \d+)?$/.test(s)) advance(Math.min(20000,Number(s.split(' ')[1]??200)));
  else if(s==='reset') reset();
  else if(/^load [012]{3}( [012]{3}){8}$/.test(s)){
    custom=s.split(' ').slice(1).map(t=>Array.from(t,Number));
    program='custom';connect();
  }
  else if(s==='four'){program='four';reset();}
  else if(/^bits [01]+$/.test(s)){start=s.slice(5);program='counter';reset();}
  else if(s==='flip') m.tape.set(m.head,m.tape.get(m.head)===1?0:1);
  else if(s==='cut'||s==='join'){cut=s==='cut';connect();}
  else if(/^seed (11|29|47)$/.test(s)){b=brains.find(x=>x.seed===Number(s.slice(5)));connect();}
  else console.log('Try bits 0000, four, flip, cut, join, reset, seed 29, run 6 or q.');
  show();rl.prompt();
});

