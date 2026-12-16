import {explorer} from './first_want.mjs';
const $=id=>document.getElementById(id);
const data=await (await fetch('/choices.json')).json();
const names={wait:'Wait',east:'Forward',north:'Left'};
const pool=Object.keys(names).map(name=>({name,slot:name==='wait'?0:30}));
const P=Pyro.kit($('loop').getContext('2d')), G=Pyro.kit($('plot').getContext('2d'));
let index=6;
function diagram(choice,same){
  P.ground(1000,505,13);
  const title=(s,x,y,size=37)=>P.label(s,x,y,{align:'center',size,bold:true});
  title('Astra',146,64);title('Pandora',504,64);title('Yin',865,64);
  // A notebook, a small colony and a ball.
  const cover=[[61,125],[170,100],[224,214],[113,245],[61,125]];
  P.hatchPoly(cover,{gap:6});P.nervous(cover,{w:3});
  P.nervous([[62,125],[59,142],[110,259],[224,229],[224,214]],{w:3});
  P.seg(86,120,138,237,{w:4});
  for(let i=0;i<4;i++)P.seg(113+i*9,144+i*17,164+i*9,132+i*17,{w:3});
  for(let i=0;i<6;i++)P.ball(505+72*Math.cos(i*Math.PI/3),177+72*Math.sin(i*Math.PI/3),14,{seed:i});
  for(let i=0;i<6;i++){
    const point=k=>[505+72*Math.cos(k*Math.PI/3),177+72*Math.sin(k*Math.PI/3)];
    P.seg(...point(i),...point(i+2),{w:2,a:.62});
    P.seg(...point(i),505,177,{w:3});
  }
  P.ball(505,177,30,{wash:Pyro.tint('ember',.55)});
  P.smudge(865,255,90,16,{a:.42});
  P.ball(865,177,78,{seed:7,wash:Pyro.tint('ash',.24)});
  P.nervous([[792,157],[818,174],[856,182],[899,179],[940,163]],{w:3});
  for(const x of [839,892])P.ball(x,150,9,{wash:Pyro.tint('ember',.55)});
  P.arrow(238,175,402,175,{head:18,w:4});
  title('Rules',320,146,30);
  P.arrow(608,175,771,175,{head:18,w:4,a:same?1:.35});
  title(names[choice],689,146,31);
  title('Builds',145,315,32);title('Chooses',505,315,32);title(same?'Measures':'Recorded',865,315,32);
  P.nervous([[863,338],[863,392],[505,392]],{w:3});
  P.arrow(505,392,505,338,{head:17,w:3});
  title('Light → memory',684,447,32);
  title(same?'Physical replay':'What if?',196,406,35);
  title(same?'Trial '+(index+1):'No new reading',196,452,28);
}
function plot(){
  const {lightSeries:ys,times}=data.trials[index];
  const n=+$('frame').value, lo=Math.floor(Math.min(...ys)),hi=Math.ceil(Math.max(...ys));
  const xy=(v,i)=>[85+579*times[i]/times.at(-1),207-163*(v-lo)/(hi-lo)];
  G.ground(700,270,5);
  for(const v of [hi,lo]){
    const [x,y]=xy(v,0);
    G.label(v.toFixed(0),x-14,y+8,{align:'right',size:27});
    G.seg(x,y,665,y,{a:.4});
  }
  const pts=ys.map(xy);
  G.line(pts.slice(0,37),{w:3.5});
  G.line(pts.slice(36),{w:2,a:.47});
  G.seg(pts[36][0],28,pts[36][0],217,{a:.65});
  G.label('37 readings for learning',290,247,{align:'center',size:25});
  G.label('11 more',592,247,{align:'center',size:24});
  G.knot(...pts[n],8);G.circle(...pts[n],14);
  $('reading').textContent=times[n].toFixed(2)+' s · '+ys[n].toFixed(2);
}
function render(){
  const trial=data.trials[index], on=$('signal').checked;
  const brain=explorer(data);
  for(const row of data.trials.slice(0,index)){
    const a=brain.choose(pool);
    if(a.name!==row.name)throw Error('Replay diverged');
    brain.observe(a,row.trace);
  }
  const policy=on?brain:explorer(data,brain.memory,'cut');
  const winner=policy.choose(pool);
  if(winner.name!==(on?trial.name:trial.cut))throw Error('Decision mismatch');
  const same=winner.name===trial.name;
  diagram(winner.name,same);
  $('answer').textContent=(same?'Choice · ':'Would choose · ')+names[winner.name];
  [...$('steps').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  const why=[
    'The local hive picked the opening direction before Yin took a step.',
    'Wait and left were both untried. Wait came first in the menu.',
    'Left was the only action still untried.',
    'One visit each. The tie went to wait.',
    'Forward and left had one visit each. Forward came first in the tie.',
    'Left had only one visit. Its sampling allowance outweighed the other scores.',
    'Two visits each. Forward gained 0.0302 from better light predictions and won.'
  ];
  $('why').textContent=same?why[index]:'All three options tied. Wait comes first in the menu. The recording still shows the real forward roll.';
  const max=policy.rank(winner);
  $('scores').replaceChildren(...pool.map(a=>{
    const row=document.createElement('div'),bar=document.createElement('i'),value=document.createElement('span');
    const score=policy.rank(a);
    if(a===winner)row.className='selected';
    bar.style.width=100*score/max+'%';
    value.textContent=score.toFixed(4);
    row.append(names[a.name],bar,value);
    return row;
  }));
  $('record').textContent='Recorded session '+trial.session+' · Ambient light';
  $('observed').textContent=names[trial.name]+' · '+(trial.seconds?(trial.peak_mm/10).toFixed(1)+' cm':'no drive');
  $('measured').textContent='Light averaged '+trial.light[0].toFixed(2)+' at the start and '+trial.light[1].toFixed(2)+' at the end of the learning window. '+(trial.seconds?'The roll lasted '+trial.seconds.toFixed(2)+' seconds.':'Yin stayed still.');
  $('link').href='/bolt#run-'+trial.session;
  $('frame').value=36;plot();
}
data.trials.forEach((row,i)=>{
  const b=document.createElement('button');b.textContent=i+1;
  b.setAttribute('aria-label','Trial '+(i+1));
  b.onclick=()=>{index=i;render()};$('steps').append(b);
});
$('signal').onchange=render;$('frame').oninput=plot;
render();
