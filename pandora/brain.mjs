/** One execution for both the motor request and the displayed internal state. */
export function createBrain(board, engine) {
  const {payload,sha256} = board;
  const {settings,body} = payload.robot;
  const {program} = payload.cases[0];
  if (board.format!=='drfrankenstein-volume' || board.version!==1 || payload.kind!=='scalar' ||
      body!=='bolt_direct' || !['patrol','reach','return'].includes(settings.goal) ||
      Object.keys(program.inputs).join()!=='x_m' || Object.keys(program.outputs).join()!=='left,right')
    throw Error('Expected a Pandora direct board');
  engine.verify({version:1,runs:payload.cases});
  const prepared=engine.prepare(program,[]);
  const cells=program.names.filter(n=>/^root\/beat\/ring\/c\d+$/.test(n));
  const slots=['root/beat/tick','root/heading/reverse','root/edge/high'];
  if(settings.goal==='return') slots.push('root/crossed/reverse');
  if(settings.goal!=='reach') slots.push('root/edge/low');
  if(cells.length*2!==settings.period) throw Error('Clock size differs');
  for(const name of [...slots,...cells]){
    const i=program.names.indexOf(name);
    if(i<0) throw Error('Missing observation '+name);
    prepared.outputs.push(i);
  }
  const step=engine.createStepper(prepared);
  let next=0;
  function controller(sample,frame){
    const x=sample?.position?.[0];
    if(!Number.isFinite(x)||frame!==next) throw Error('Expected consecutive locator frames');
    const [left,right,tick,memory,high,...values]=step([[program.inputs.x_m[0],x]]);
    if(!Number.isFinite(left)||!Number.isFinite(right)) throw Error('Invalid motor output');
    const done=settings.goal==='reach'?memory:settings.goal==='return'?values.shift():false;
    const low=settings.goal==='reach'?false:values.shift();
    next++;
    return {left,right,mind:{sha256,settings,tick,high,low,done,
      reverse:settings.goal!=='reach' && memory,cells:values}};
  }
  controller.traceMind=true;
  return controller;
}

// The same signed clock and memory drawing on the dashboard and in the editor.
export function drawMotorBrain(P,row,history){
  const label=(s,x,y,size=19)=>P.label(s,x,y,{align:"center",size,bold:true});
  const cm=x=>Math.round(x*100)+" cm";
  const {cells,settings:s,reverse,done,tick}=row.mind;
  const n=cells.length;
  const pts=cells.map((_,i)=>[162+90*Math.sin(i*Math.PI*2/n),139-90*Math.cos(i*Math.PI*2/n)]);
  P.circle(162,139,125,{a:.42});
  for(let i=0;i<n;i++){
    const [a,b]=pts[i], [c,d]=pts[(i+1)%n];
    P.tube([[a,b],[c,d]],5,{seed:i});
    P.arrow(a*.6+c*.4,b*.6+d*.4,a*.4+c*.6,b*.4+d*.6,{w:1.6});
  }
  cells.forEach((v,i)=>{
    const [a,b]=pts[i];
    if(v) P.smudge(a,b,37,37,{a:.6,tint:v>0?'ember':'ash'});
    P.ball(a,b,18,{wash:Pyro.tint(v<0?'ash':'ember',v?.76:.06),seed:i+2});
    if(i===0) P.circle(a,b,23,{w:2});
    if(v) label(v>0?'+':'−',a,b+8,26);
    else P.knot(a,b,3);
  });
  label(tick?'Beat':'Clock',162,137,23);
  label(n*2+' frames',162,162,16);
  label('Direction memory',493,38,21);
  const dir=reverse?-1:1;
  P.arrow(492-dir*67,86,492+dir*67,86,{w:3});
  P.ball(492,86,25,{wash:Pyro.tint(done?'ash':'ochre',.4)});
  P.knot(492+dir*10,82,3);
  label(done?'Brake latched':reverse?'Back to start':'Outward',492,136,21);
  label('Recent requests',493,177,19);
  for(let i=0;i<20;i++){
    const a=341+i*16, v=history[history.length-20+i]?.left;
    P.knot(a,214,1.8);
    if(v)P.ball(a,214-Math.sign(v)*16,6,{wash:Pyro.tint(v>0?'ember':'ash',.8)});
  }
  P.seg(42,294,678,294,{w:2});
  const project=z=>360+Math.max(-.6,Math.min(.6,z))*520;
  for(let i=-6;i<=6;i++)P.seg(360+i*52,294,360+i*52,302);
  for(const z of [s.goal==='patrol'?-s.distance/100:0,s.distance/100]){
    const a=project(z);
    P.seg(a,257,a,307,{w:2});P.knot(a,257,4);label(cm(z),a,332,17);
  }
  const pos=project(row.x);
  P.smudge(pos,293,25,6,{a:.45});
  P.ball(pos,275,18,{wash:Pyro.tint('ochre',.4)});
  P.circle(pos,275,13,{a:.6});
  P.knot(pos+dir*7,273,3);
}

// A passive observer sees a drive edge and a confirmation of travel.
// Only the recorded observer output supplies the pending state.
export function drawObserver(P,frames,i){
  const r=frames[i], on=r.pending;
  const edge=r.motor>0 && !(frames[i-1]?.motor>0);
  const cleared=frames[i-1]?.pending===true && on===false;
  const label=(s,x,y,size=23)=>P.label(s,x,y,{align:'center',size,bold:true});
  const cell=(x,y,r,active)=>{
    if(active)P.smudge(x,y,r*1.6,r*1.6,{tint:'ember',a:.33});
    P.ball(x,y,r,{wash:Pyro.tint(active?'ember':'ochre',active?.76:.09),seed:x+y});
    P.circle(x,y,r+5,{a:.5});
    P.knot(x,y,active?6:3);
  };
  P.ground(720,360,32);
  for(const [y,end,active] of [[74,112,edge],[208,170,cleared]]){
    const pts=[[146,y],[198,y],[254,end],[302,end]];
    P.tube(pts,active?6:3,{seed:y});
    P.arrow(267,end,302,end,{w:2});
    cell(118,y,21,active);
  }
  P.tube([[413,141],[565,141]],on?6:3);
  P.arrow(515,141,562,141,{w:2});
  P.line([[331,99],[308,58],[352,33],[403,56],[386,101]],{w:2});
  P.arrow(403,56,386,101,{w:2});
  cell(357,141,46,on);
  cell(599,141,29,on);
  label('Drive',118,128);label('Travel',118,262);
  label('Memory',357,228,26);
  label(on?'Pending':'Clear',599,211,27);
  label('Set',267,86,19);label('Clear',263,205,19);
  const pos=j=>52+j*616/Math.max(1,frames.length-1);
  P.seg(52,299,668,299,{a:.44});
  frames.forEach((f,j)=>{
    if(f.pending && j)P.seg(pos(j-1),299,pos(j),299,{w:4,a:.7});
    P.knot(pos(j),299,f.pending?4:2);
  });
  P.circle(pos(i),299,10,{w:2});
  label('Frame '+r.frame+'   ·   '+r.t.toFixed(2)+' s',360,342,21);
}

