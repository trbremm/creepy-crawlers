'use strict';
const $=q=>document.querySelector(q), canvas=$('canvas'), ctx=canvas.getContext('2d');
const P=Pyro.kit(ctx), {PI,sin,cos,abs}=Math;
const text={
 ciliate:['Paramecium','Two ends, one beat','Place a probe in front of the swimmer or just behind it.','Touch nose','Try touching the tail instead. Watch the sign of the beat. A front tap can send the swimmer backwards, while a rear tap speeds it up.'],
 polyp:['Hydra','A ripple of touch','Drag the probe from the tentacles down the column.','Touch middle','Leave the probe still. As the column shortens, it can pull away from the contact and stretch out again.'],
 flatworm:['Planarian','A pair of shaded eyes','Move the lamp above or below the pointed head.','Move lamp','Place the lamp behind the worm. Watch both eyes go quiet. The head can turn away from a light that falls on just one eye.'],
 larva:['Fly larva','Smelling on the move','Drag the scent source across the path of the moving head.','Move scent','Lift the scent and watch the head angle. The circuit can get stuck going in circles. A head sweep changes the next smell.'],
 nematode:['C. elegans','A wave down the spine','Drop a food bead on the head or brush it against the tail.','Feed head','Hold the bead at the mouth until the worm curls. Lift it and look for the bend travelling toward the tail. Food is replenished while the bead stays in place.']
};
let sim,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,history=[],meters=[];
const colors=v=>Pyro.tint(v<0?'ash':'ember',.88);
function drawAnimal(){
  const {kind,b}=sim,p=sim.shape();
  if(kind==='polyp'){
    P.ball(360,320,49,{ry:8,n:170});
    P.tube(p,[19,22,18,14],{wash:Pyro.tint('moss',.16)});
    for(let i=0;i<3;i++){
      const y=(p[i][1]+p[i+1][1])/2;
      P.circle(360,y,18,{ry:5,a:.45});
      P.ball(360,y,4+sim.drive[sim.profile.outputs[i]]*5,{fill:Pyro.tint('ember',.65)});
    }
    for(let i=-4;i<=4;i++){
      const y=p[0][1];
      P.tube(Array.from({length:14},(_,j)=>[360+i*(4+j*1.6)+sin(i+j*.44)*j*.65,y-j*(5-abs(i)*.56)+sin(i+j*.45)*3]),Array.from({length:14},(_,j)=>4-j*.24),{seed:i+6});
    }
    P.ball(...p[0],19,{ry:7});return;
  }
  if(kind==='nematode'){
    const path=[p[0]];
    for(let i=1;i<4;i++){
      for(let j=0;j<6;j++){
        const u=j/6;
        path.push([0,1].map(k=>p[i][k]+.5*((1-u)**2*(p[i-1][k]-p[i][k])+u*u*(p[i+1][k]-p[i][k]))));
      }
    }
    path.push(p[4]);
    P.tube(path,path.map((_,i)=>10-8*(i/19)**4),{wash:Pyro.tint('moss',.13)});
    P.nervous(path,{w:.9,a:.7});P.ball(...p[0],9);
    P.ball(...p[0],4+sin(b.phase)*2,{fill:Pyro.tint('ember',.75)});return;
  }
  if(kind==='larva'){
    for(let j=-6;j<=6;j++){
      const a=b.h-b.angle*Math.max(j/6,0),r=j*10;
      const x=b.x+r*cos(a),y=b.y+r*sin(a);
      P.ball(x,y,11,{ry:21-.32*j*j+2*sin(b.phase-j),rot:a,seed:j+20,n:45});
    }
    P.ball(...p[0],9,{fill:Pyro.tint('ember',.65)});return;
  }
  ctx.save();ctx.translate(b.x,b.y);ctx.rotate(b.h);
  if(kind==='ciliate'){
    for(let i=0;i<80;i++){
      const a=i*PI/40,x=65*cos(a),y=32*sin(a);
      P.line([[x,y],[x+5*cos(a),y+5*sin(a)],[x+11*cos(a)-6+5*sin(b.phase+i*.4),y+10*sin(a)]],{w:1,a:.72,seed:i,ends:false});
    }
    P.ball(0,0,65,{ry:32,n:510,seed:55});
    P.circle(0,0,60,{ry:28,w:1,a:.55});
    P.ball(-10,1,18,{ry:10,n:95,rot:-.37,fill:Pyro.tint('moss',.32)});
    for(const [x,y,r] of [[-39,5,8],[21,-12,6],[41,4,9],[10,12,4]])P.ball(x,y,r);
    P.nervous([[39,19],[15,9],[7,4],[12,0],[24,3],[41,13]]);
  }else{
    ctx.rotate(-b.angle);
    P.tube([[-66,0],[-45,0],[0,0],[32,0],[48,0],[60,0]],[1,13,18,18,27,2],{wash:Pyro.tint('ochre',.23)});
    for(let i=-4;i<=3;i++)for(const d of [-1,1])P.thread([i*9,0],[i*9-6,d*12],{a:.5});
    ctx.translate(56,0);ctx.rotate(b.angle);
    for(const side of [-1,1])P.ball(0,side*12,4,{fill:Pyro.ink(.9)});
  }
  ctx.restore();
}
function draw(){
  const {cue,kind,brain,b}=sim;
  ctx.setTransform(2,0,0,2,0,0);P.ground(720,470,7);
  ctx.save();ctx.beginPath();ctx.rect(0,0,720,372);ctx.clip();
  if(history.length>1)for(let i=1;i<history.length;i++){
    const [x,y]=history[i],a=history[i-1];
    if(Math.hypot(a[0]-x,a[1]-y)<50)P.line([a,[x,y]],{a:.46*i/history.length,w:2,ends:false});
  }
  if(cue.on){
    const {x,y}=cue,field=kind==='flatworm'||kind==='larva';
    for(let j=1;j<=4;j++){
      let r=j*(field?29:11);
      ctx.beginPath();ctx.arc(x,y,r,0,2*PI);ctx.fillStyle=Pyro.tint(kind==='larva'?'moss':'ochre',.08);ctx.fill();
      P.circle(x,y,r,{a:.42-j*.07,w:1});
    }
  }
  const xs=[0],ys=[0];
  if(b.x<150)xs.push(720);
  if(b.x>570)xs.push(-720);
  if(b.y<150)ys.push(372);
  if(b.y>222)ys.push(-372);
  for(const x of xs)for(const y of ys){
    ctx.save();ctx.translate(x,y);drawAnimal();ctx.restore();
  }
  if(cue.on)P.ball(cue.x,cue.y,9,{fill:Pyro.tint('ember',.8)});
  ctx.restore();
  P.thread([0,372],[720,372],{a:.65,sag:0});
  ctx.fillStyle=Pyro.ink(.9);ctx.font='italic 19px Georgia';
  ctx.fillText('Senses',24,406);ctx.fillText('Motors',24,448);
  const pos=c=>[165+c.x*470/(brain.cells.length/2-1),400+42*c.y];
  for(const {c,links} of brain.sites)for(const {src,weight} of links){
    P.thread(pos(src),pos(c),{a:.38+.57*abs(src.signal),sag:weight<0?-7:4,w:1+abs(src.signal)});
  }
  for(const {c} of brain.sites){
    const [x,y]=pos(c);P.ball(x,y,11,{n:18});
    P.knot(x,y,2);ctx.beginPath();ctx.arc(x,y,2+8*abs(c.signal),0,2*PI);
    ctx.fillStyle=colors(c.signal);ctx.fill();
  }
  for(const {key,input,bar,out} of meters){
    const v=(input?(sim.before||sim.sense()):sim.drive)[key],signed=Bodies.range(key)[0]<0;
    bar.style.width=abs(v)*(signed?50:100)+'%';
    bar.style.left=(signed?50+Math.min(0,v)*50:0)+'%';
    bar.className=v<0?'neg':'';
    out.value=v.toFixed(2);
  }
  $('#clock').value='Tick '+sim.t;
  $('#pause').textContent=playing?'Pause':'Play';
}
function reset(kind){
  sim=Bodies.create(kind);history=[];meters=[];
  const [name,title,hint,action,tip]=text[kind];
  $('#tag').textContent=name;$('#title').textContent=title;$('#hint').textContent=hint;
  $('#action').textContent=action;$('#tip').textContent=tip;
  $('#count').textContent=sim.brain.cells.length+' cells';
  for(const btn of document.querySelectorAll('#species button'))btn.setAttribute('aria-pressed',String(btn.id===kind));
  const box=$('#meters');box.replaceChildren();
  for(const group of ['inputs','outputs']){
    const label=document.createElement('small');label.textContent=group;box.append(label);
    for(const key of sim.profile[group]){
      const row=document.createElement('div');row.className='meter';
      row.innerHTML='<span>'+key+'</span><div class="bar"><i></i></div><output></output>';
      box.append(row);meters.push({key,input:group==='inputs',bar:row.querySelector('i'),out:row.querySelector('output')});
    }
  }
  draw();
}
function advance(){
  sim.tick();history.push(sim.shape()[0]);if(history.length>150)history.shift();draw();
}
function place(x,y){
  Object.assign(sim.cue,{x,y,on:true});draw();
}
for(const [kind,[name]] of Object.entries(text)){
  const btn=document.createElement('button');btn.id=kind;btn.textContent=name;btn.onclick=()=>reset(kind);$('#species').append(btn);
}
$('#pause').onclick=()=>{playing=!playing;draw()};
$('#step').onclick=()=>{playing=false;advance()};
$('#reset').onclick=()=>reset(sim.kind);
$('#clear').onclick=()=>{sim.cue.on=false;draw()};
$('#action').onclick=()=>{
  if(sim.kind==='polyp')place(360,(sim.shape()[1][1]+sim.shape()[2][1])/2);
  else if(['flatworm','larva'].includes(sim.kind))place(sim.cue.x>360?220:510,sim.cue.y>186?84:280);
  else place(...sim.shape()[0]);
};
function point(e){
  const r=canvas.getBoundingClientRect(),y=(e.clientY-r.top)*470/r.height;
  if(y<=372)place((e.clientX-r.left)*720/r.width,y);
}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);point(e)};
canvas.onpointermove=e=>{if(canvas.hasPointerCapture(e.pointerId))point(e)};
reset('ciliate');
setInterval(()=>{if(playing)advance()},65);
