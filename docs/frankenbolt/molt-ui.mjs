const ui=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), context=canvas.getContext('2d'), pen=Pyro.kit(context);
context.scale(2,2);
let animal,plan,target,step,playing=false,angle=0,frame,down;
function run(value){
  playing=value;
  ui('play').textContent=playing?'Pause':'Continue';
}
function reset(){
  run(false);step=0;frame=null;target={};plan=lesson(701);
  animal=moltingHome(specimens.board,701,{brain:specimens.parents[ui('origin').value]},ui('mode').value);
  paint();
}
function advance(){
  const input=plan(step,step>=992);
  if(ui('free').checked)input.brake=false;
  HyperBench.springs(animal.brain,animal.board.material.contraction);
  frame=encounter(animal,input,target);
  step++;
  if(step===animal.event?.tick||step===1984)run(false);
}
function batch(n){
  for(let i=0;i<n&&step<1984;i++){
    advance();
    if(step===animal.event?.tick)break;
  }
  paint();
}
function paint(){
  const s=animal.brain,e=animal.event,b=animal.board;
  const k=e?.trigger??s.rest.indexOf(Math.max(...s.rest));
  const [i,j]=b.bonds[k], tip=e?.node;
  const pts=b.geometry.xyz.map(([x,y,z])=>[244+164*(x*Math.cos(angle)-y*Math.sin(angle)),
    233+115*(z-1.6)+74*(x*Math.sin(angle)+y*Math.cos(angle))]);
  pen.ground(780,480,24);
  pen.label('I    /    The whole tissue',24,32,{size:21});
  pen.label('II    /    Bond '+k,507,32,{size:21});
  pen.seg(480,20,480,456,{a:.4});
  for(let n=0;n<b.bonds.length;n++){
    const [a,c]=b.bonds[n], fraction=s.rest[n]/.06;
    pen.line([pts[a],pts[c]],{a:.13+.75*fraction,w:1+3*fraction,ends:false,seed:n});
  }
  pts.forEach(([x,y],n)=>pen.ball(x,y,3+9*Math.abs(s.activity[n]??0),{seed:n,wash:Pyro.tint('ash',.32)}));
  pen.nervous([pts[i],pts[j]],{w:4});
  const a=[537,235],c=[717,235],m=[627,122];
  pen.nervous([a,c],{w:4});
  if(tip!=null){
    const [left,right]=e.ends;
    pen.line([pts[left],pts[tip],pts[right]],{w:5,col:Pyro.tint('moss',1)});
    pen.ball(...pts[tip],9,{wash:Pyro.tint('moss',.9)});
    pen.line([a,m,c],{w:3});
    pen.ball(...m,16,{wash:Pyro.tint('moss',.7)});
    pen.label('New site '+tip,627,86,{size:19,align:'center'});
    pen.label('New lengths · retained strain',506,319,{size:18});
    pen.label(s.rest.slice(-2).map(v=>(v*100).toFixed(3)+'%').join('    /    '),506,348,{size:21});
  }else{
    pen.circle(...m,15,{a:.3});
    pen.label('Waiting for strain',627,86,{size:18,align:'center'});
  }
  for(const [p,n] of [[a,i],[c,j]]){
    pen.ball(...p,14,{wash:Pyro.tint('ember',.55)});
    pen.label(String(n),p[0],p[1]+35,{size:18,align:'center'});
    pen.circle(...pts[n],10,{w:2});
  }
  pen.label('Original · '+(s.rest[k]*100).toFixed(3)+'% / 6%',508,399,{size:18});
  pen.seg(510,424,740,424,{a:.2,w:6});
  pen.seg(510,424,510+230*s.rest[k]/.06,424,{w:6});
  pen.label('Drag to rotate    ·    '+pts.length+' sites    /    '+b.bonds.length+' bonds',24,451,{size:19});
  ui('clock').textContent=(step/10).toFixed(1)+' s   /   '+(frame?.restrained?'Braking':'Rolling')+'   /   Light '+s.light.toFixed(1);
  ui('status').textContent=!e?'Waiting for the first full bond':('Grew at '+e.tick/10+' s · '+(s.rest.at(-1)>0?'exchanging':'new tissue'));
  ui('proof').textContent=!e?'All 107 old bonds are still present.':e.before.rest.filter((v,n)=>v===e.after.rest[n]).length+' of 107 old values unchanged at birth.';
}
ui('play').onclick=()=>{if(step>=1984)reset();run(!playing);};
ui('block').onclick=()=>{run(false);batch(62);};
ui('skip').onclick=()=>{run(false);batch(1984-step);};
ui('reset').onclick=reset;
ui('mode').onchange=ui('origin').onchange=reset;
canvas.onpointerdown=e=>{down=e.clientX;canvas.setPointerCapture(e.pointerId);};
canvas.onpointermove=e=>{if(down!=null){angle+=(e.clientX-down)*.012;down=e.clientX;paint();}};
canvas.onlostpointercapture=()=>down=null;
reset();
setInterval(()=>{if(playing)batch(1);},100);
