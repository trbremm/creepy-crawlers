'use strict';
const byId=id=>document.getElementById(id);
const token=document.querySelector('[name=token]').content;
const colors=['#77e6fc','#ffba72'],white='#e1f1ff',soft='#9bb3c9',grid='#35546d',violet='#bfabff';
const icons={
 play:'M6 4 L20 12 6 20Z',pause:'M8 5V19 M16 5V19',stop:'M5 5H19V19H5Z',
 scan:'M12 12h.1 M16 8a6 6 0 0 1 0 8 M8 8a6 6 0 0 0 0 8 M19 5a10 10 0 0 1 0 14 M5 5a10 10 0 0 0 0 14',
 restart:'M4 10a8 8 0 1 1 1 7 M4 4v6h6',edge:'M5 5l10 7-10 7z M19 5v14',
 gear:'M3 6h4m4 0h10M3 12h11m4 0h3M3 18h6m4 0h8M7 4h4v4H7zM14 10h4v4h-4zM9 16h4v4H9z',
 reset:'M4 9V4h5 M15 4h5v5 M20 15v5h-5 M9 20H4v-5 M9 12h6 M12 9v6'
};
function icon(el,name){
  el.querySelector('i')?.remove();
  el.insertAdjacentHTML('afterbegin','<i aria-hidden="true"><svg viewBox="0 0 24 24"><path d="'+icons[name]+'"/></svg></i>');
}
const num=(v,n=2)=>Number.isFinite(v)?v.toFixed(n):'—';
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const norm=v=>v?Math.hypot(v.x,v.y,v.z):NaN;
const latest=(rows,get)=>{for(let i=rows.length-1;i>=0;i--){const v=get(rows[i]);if(v!=null)return v;}};
const empty={yin:[],yang:[]};
let scanning=false,restarting=false,seq=0,net=0,slice=0,rotation=.66,sim=null,source='live',paused=false;
let held=null;
let cursor=0,lastPaint=0,start=0,end=0,drag=null,exampleTime=0,initialized=false,online=false;
const keys=['yin','yang'];
function make(key,i){
  const el=byId('robot').content.firstElementChild.cloneNode(true);
  el.id=key;
  const name=i?'Yang':'Yin';
  el.querySelector('h2').textContent=name;
  el.querySelector('.tag').textContent=i?'SPRK+':'BOLT';
  byId('center')[i?'after':'before'](el);
  const $=n=>el.querySelector('[data-id="'+n+'"]');
  for(const [id,title] of [['start','Start'],['stop','Stop'],['gear','Settings for']]){
    $(id).title=title+' '+name;
    $(id).setAttribute('aria-label',$(id).title);
  }
  $('mesh').setAttribute('aria-label',name+' brain. Use left and right arrows to rotate.');
  const send=action=>request(key+':'+action);
  const b={key,i,name,$,color:colors[i],rows:[],sequence:0,busy:false,editing:false,points:[],version:'',view:[]};
  $('gear').onclick=()=>{
    $('settings').hidden=!$('settings').hidden;
    $('gear').setAttribute('aria-expanded',!$('settings').hidden);
  };
  $('start').onclick=()=>{showLive();send($('device').value);};
  $('stop').onclick=()=>send('stop');
  $('brain').onchange=()=>send('brain='+$('brain').value);
  $('device').onchange=sync;
  $('level').oninput=()=>{b.editing=true;$('units').textContent=$('level').value;};
  $('level').onchange=async()=>{await send('level='+$('level').value);b.editing=false;};
  $('signals').onclick=e=>byId('network').children[clamp(Math.floor(e.offsetX*5/e.currentTarget.clientWidth),0,4)].click();
  $('mesh').onkeydown=e=>{
    if(['ArrowRight','ArrowLeft'].includes(e.key)){rotation+=e.key==='ArrowRight'?.14:-.14;e.preventDefault();}
  };
  $('mesh').onpointerdown=e=>{
    drag={x:e.clientX,angle:rotation};
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  $('mesh').onlostpointercapture=()=>{drag=null;};
  $('mesh').onpointermove=e=>{
    if(drag)rotation=drag.angle+(e.clientX-drag.x)*.012;
    b.hover=[e.offsetX,e.offsetY];
  };
  $('mesh').onpointerleave=()=>{b.hover=null;};
  b.update=s=>{
    b.busy=s.busy;b.status=s.status;
    $('brain').value=s.brain;
    const version=JSON.stringify(s.devices);
    if(version!==b.version){
      const opts=Object.entries(s.devices).map(([v,n])=>new Option(n.split(' / ')[0],v));
      if(opts.length!==1)opts.unshift(new Option('Select device',''));
      $('device').replaceChildren(...opts);b.version=version;
    }
    if(!b.editing)$('units').textContent=$('level').value=s.level;
    if(s.first===b.sequence&&s.count)b.rows=b.rows.concat(s.rows).slice(-s.count);
    else b.rows=s.rows;
    b.sequence=s.sequence??0;
    for(const row of s.rows)if(row.received)row.at=row.received;
  };
  return b;
}
const boards=keys.map(make);
document.querySelectorAll('[data-icon]').forEach(el=>icon(el,el.dataset.icon));
function sync(){
  for(const b of boards){
    const $=b.$,locked=!online||b.busy||scanning;
    $('brain').disabled=locked;
    $('device').disabled=locked||!b.version||b.version==='{}';
    $('start').disabled=locked||!$('device').value||source!=='live';
    $('stop').disabled=!b.busy;
    $('level').disabled=!online;
    const label=b.status||'Offline';
    $('status').title=label;
    $('status').textContent=label.includes('Battery')?label.includes('CHARGING')?'Charging':'Check power':label.replace('Scan for device','Idle');
    $('status').classList.toggle('on',b.busy);
  }
  byId('both').disabled=boards.some(b=>b.$('start').disabled);
  byId('scan').disabled=scanning||!online;
  byId('example').disabled=boards.some(b=>b.busy);
  byId('live').setAttribute('aria-pressed',source==='live');
  byId('example').setAttribute('aria-pressed',source==='simulation');
}
function freeze(v){
  if(v&&!paused)held=Object.fromEntries(boards.map(b=>[b.key,b.rows.slice()]));
  if(!v)held=null;
  paused=v;
  icon(byId('pause'),v?'play':'pause');
  byId('pause').title=v?'Resume display':'Freeze display only';
  byId('pause').setAttribute('aria-label',byId('pause').title);
}
function showLive(){source='live';freeze(false);sync();}
byId('live').onclick=showLive;
byId('example').onclick=async()=>{
  source='simulation';sync();
  try{
    sim??=await (await fetch('/example')).json();
    exampleTime=17;freeze(false);
  }catch{showLive();byId('notice').textContent='Simulation unavailable. Restart the dashboard to load the new view.';}
};
byId('pause').onclick=()=>freeze(!paused);
byId('edge').onclick=()=>{exampleTime=0;freeze(false);};
byId('time').oninput=e=>{
  cursor=start+(end-start)*e.target.value/1000;exampleTime=cursor;freeze(true);
};
[...byId('network').children].forEach((el,i)=>el.onclick=()=>{
  net=i;
  [...byId('network').children].forEach((x,j)=>x.setAttribute('aria-pressed',j===i));
});
byId('layer').oninput=e=>{
  slice=+e.target.value;byId('depth').textContent=slice?slice+'/7':'All';
};
byId('reset').onclick=()=>{rotation=.66;byId('layer').value=0;byId('layer').oninput({target:byId('layer')});};
function surface(canvas){
  const w=canvas.clientWidth,h=canvas.clientHeight,d=Math.min(devicePixelRatio,2);
  if(canvas.width!==Math.round(w*d)||canvas.height!==Math.round(h*d)){
    canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
  }
  const c=canvas.getContext('2d');
  c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,w,h);
  c.lineCap=c.lineJoin='round';
  function line(points,col=grid,width=1,opacity=1){
    c.globalAlpha=opacity;c.beginPath();c.strokeStyle=col;c.lineWidth=width;
    for(const p of points)c.lineTo(...p);
    c.stroke();c.globalAlpha=1;
  }
  function dot(x,y,r,color,alpha=1){
    c.globalAlpha=alpha;c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();c.globalAlpha=1;
  }
  function text(str,x,y,color=soft,size=11,align='center',bold=false){
    c.font=(bold?'bold ':'')+size+'px Consolas, monospace';c.textAlign=align;
    c.fillStyle=color;c.textBaseline='middle';c.fillText(str,x,y);
  }
  function halo(x,y,r,col,a){
    const grad=c.createRadialGradient(x,y,0,x,y,r);grad.addColorStop(0,col);grad.addColorStop(1,col+'00');
    c.globalAlpha=a;c.fillStyle=grad;c.fillRect(x-r,y-r,2*r,2*r);c.globalAlpha=1;
  }
  return {c,w,h,line,dot,text,halo};
}
function spark(s,rows,fn,x,y,w,h,color,scale=0){
  const vals=rows.slice(-55).map(fn);
  const peak=Math.max(1e-8,scale,...vals.filter(Number.isFinite).map(Math.abs));
  const pts=[];
  vals.forEach((v,i)=>{if(Number.isFinite(v))pts.push([x+w-(vals.length-1-i)*w/54,y-v/peak*h]);});
  s.line([[x,y],[x+w,y]],grid,1,.65);
  if(pts.length){s.line(pts,color,1.3);s.dot(...pts.at(-1),2,color);}
}
// Restore each peak before comparing frames. A fixed per-organ response
// curve keeps near-zero frames dim even when they contain a local maximum.
const responseScale=[.52,.09,.07,.006,.006];
function strength(x,j){
  const u=Math.abs(x)/responseScale[j];
  return u/(1+u);
}
function pulseFrames(rows,j){
  const frames=[],last=rows.at(-1);
  for(let i=rows.length-1;i>=0&&frames.length<6;i--){
    const r=rows[i],f=r.fields?.[j],age=last.t-r.t;
    if(!f||age>.48||age<0||(i<rows.length-1&&rows[i+1].t-r.t>.3))break;
    const raw=atob(f[1]);
    const values=Float32Array.from(raw,x=>((x.charCodeAt(0)+128)%256-128)*f[0]/127);
    frames.push({values,age});
    if(r.reconnected)break;
  }
  return frames;
}
const stamps=new Map();
function bloom(c,x,y,radius,color,alpha){
  if(!(alpha>.005))return;
  if(!stamps.has(color)){
    const tile=document.createElement('canvas');
    tile.width=tile.height=144;
    const ctx=tile.getContext('2d'),g=ctx.createRadialGradient(72,72,0,72,72,72);
    for(const [t,a] of [[0,'ff'],[.12,'ce'],[.32,'7e'],[.55,'36'],[.8,'0c'],[1,'00']])
      g.addColorStop(t,color+a);
    ctx.fillStyle=g;ctx.fillRect(0,0,144,144);stamps.set(color,tile);
  }
  c.globalAlpha=Math.min(1,alpha);
  c.drawImage(stamps.get(color),x-radius,y-radius,radius*2,radius*2);
  c.globalAlpha=1;
}
function clouds(c,points,frames,unit,col){
  c.save();
  c.globalCompositeOperation='lighter';
  // A soft, short exposure of earlier measurements. No synthetic oscillation.
  for(const {values,age} of frames.slice().reverse()){
    const weight=age===0?1:.31*Math.exp(-age/.16);
    for(const {index,p} of points){
      const v=values[index],a=strength(v,net);
      const color=v<0?'#ab88ff':col;
      const radius=unit*(.76+1.12*a)*(slice?1.32:1);
      bloom(c,...p,radius,color,a*weight*(slice?1.1:.7));
      if(!age){
        bloom(c,...p,radius*.46,color,a*.64);
        bloom(c,...p,radius*.22,'#fffaff',a*a);
      }
    }
  }
  c.restore();
}
function signals(b){
  const {w,h,c,text,line}=surface(b.$('signals'));
  const r=b.view.at(-1);
  ['Sensory','Choice','Motor','Light L','Light R'].forEach((label,j)=>{
    const x=(j+.5)*w/5;
    const peak=r?.fields?.[j]?.[0],a=strength(peak??0,j);
    const y=h*.35;
    c.strokeStyle=grid;c.lineWidth=.8;
    c.beginPath();c.arc(x,y,8,0,7);c.stroke();
    bloom(c,x,y,8+20*a,b.color,a);
    bloom(c,x,y,3+9*a,white,a*a);
    text(label,x,h-10,j===net?b.color:soft,w<340?10:11);
    if(j===net)line([[x-17,h-1],[x+17,h-1]],b.color,2);
  });
}
let pulses=true,playRate=1;
byId('rate').onclick=()=>{
  playRate=playRate===1?.5:playRate===.5?.25:1;
  byId('rate').textContent=playRate+'×';
};
byId('pulses').onclick=()=>{
  pulses=!pulses;byId('pulses').setAttribute('aria-pressed',pulses);
  byId('pulses').textContent=pulses?'Pulses':'Mesh';
};
function machine(b){
  signals(b);
  const s=surface(b.$('mesh')), {w,h,c,line,dot,text,halo}=s;
  if(w<1||h<220)return;
  const r=b.view.at(-1),rows=b.view,col=b.color,mid=w/2;
  const field=r?.fields?.[net],raw=field?atob(field[1]):'';
  const values=Array.from(raw,x=>((x.charCodeAt(0)+128)%256-128)/127);
  const frames=pulses?pulseFrames(rows,net):[];
  const glowing=!!field&&field[0]>0;
  const top=89,bottom=h-110,cy=(top+bottom)/2;
  const unit=Math.min(w*.113,(bottom-top)*.155),gap=(bottom-top-unit*2.35)/6;
  const rotationCos=Math.cos(rotation),rotationSin=Math.sin(rotation);
  const project=(x,y,z)=>[mid+unit*(slice?1.12:1)*(x*rotationCos-y*rotationSin),
    cy+(slice?0:gap*z)+unit*(slice?.86:.405)*(x*rotationSin+y*rotationCos)];
  const active=!!r&&r.t>=0;
  const flowing=active&&online&&!paused&&(source==='simulation'||b.status==='Running');
  const phase=flowing?(r.t*2)%1:0;
  const pen=Pyro.kit(c);
  function wire(pts,intensity=0){
    line(pts,col,1,.25+intensity*.36);
    if(pulses){
      if(intensity){
        bloom(c,...pts[0],16,col,intensity*.85);
        bloom(c,...pts.at(-1),18,col,intensity*.7);
      }
      return;
    }
    if(!flowing||!intensity)return;
    const a=phase*(pts.length-1),k=Math.floor(a);
    const [x,y]=pts[k].map((v,j)=>v+(pts[k+1][j]-v)*(a-k));
    dot(x,y,2,col,.5+intensity*.5);
  }
  const sensors=[['ACCEL',a=>norm(a.acceleration),'g'],['GYRO',a=>norm(a.gyroscope),'°/s'],['SPEED',a=>a.velocity,'m/s']];
  sensors.forEach(([label,fn,unit],i)=>{
    const x=(i+.5)*w/3,level=r?fn(r):NaN;
    text(label,x,17,soft,11);
    spark(s,rows,fn,x-w*.122,48,w*.244,20,col);
    text(num(level,i===1?1:2)+' '+unit,x,62,white,w<340?10:12);
    wire([[x,76],[x,83],[mid+(i-1)*w*.15,98],[mid+(i-1)*w*.15,cy-gap*3]],Number.isFinite(level)?clamp([Math.abs(level-1)*3,level/150,level*3][i],0,1):0);
  });
  const points=[];
  halo(mid,cy,unit*4.4,col,!pulses&&glowing?.1:.035);
  for(let z=0;z<7;z++){
    if(slice&&z!==slice-1)continue;
    const plane=[[-2,-2],[2,-2],[2,2],[-2,2],[-2,-2]].map(([x,y])=>project(x,y,z-3));
    c.beginPath();plane.forEach(v=>c.lineTo(...v));c.fillStyle=z===3?'#7498d525':'#0a1e2b33';c.fill();
    c.globalAlpha=pulses?.45:1;
    pen.nervous(plane,{col:z===3?'#b8cafa88':col+'52',jit:.65,w:.6,ends:false,seed:z});
    c.globalAlpha=1;
    for(let y=0;y<5;y++)for(let x=0;x<5;x++){
      const index=z*25+y*5+x,p=project(x-2,y-2,z-3);
      const val=values[index]||0,mag=Math.sqrt(Math.abs(val));
      points.push({p,index,x,y,z,val,mag});
      if(pulses)continue;
      for(const [dx,dy,dz] of [[1,0,0],[0,1,0],[0,0,1]]){
        if(x+dx===5||y+dy===5||z+dz===7||(slice&&dz))continue;
        const q=project(x-2+dx,y-2+dy,z-3+dz);
        const a=Math.max(mag,Math.sqrt(Math.abs(values[index+dx+5*dy+25*dz]||0)));
        line([p,q],val<0?violet:col,.6+a*.8,.105+a*.39);
      }
    }
  }
  if(pulses){
    for(const {p} of points)dot(...p,.78,soft,.38);
    clouds(c,points,frames,unit,col);
  }else for(const {p,val,mag,z} of points){
    const color=val<0?violet:col;
    if(mag>.21)halo(...p,3+mag*11,color,.52*mag);
    dot(...p,1.05+mag*3.1,mag>.83?white:color,.36+.64*mag);
    if(z===3&&mag>.5){c.beginPath();c.arc(...p,mag*6.6,0,7);c.strokeStyle=color;c.stroke();}
  }
  for(const [index,label] of (net<3?[[0,'L'],[3,'L+R'],[6,'R']]:[[4,'IN'],[6,'OUT']])){
    if(slice&&index!==slice-1)continue;
    const y=cy+(slice?0:(index-3)*gap);
    text(label,18,y,index===3?white:col,11);
    line([[32,y],[w*.16,y]],col,1,.45);
  }
  const peak=field?field[0].toPrecision(2):'—';
  text(slice?'Z '+(slice-1):'5×5×7',w-10,top+14,soft,10,'right');
  text('±'+peak,w-10,bottom-5,soft,10,'right');
  if(!field){
    c.fillStyle='#071422ed';c.fillRect(mid-86,cy-14,172,28);
    text(r?'No field in this frame':'Waiting for samples',mid,cy,white,12);
  }
  const light=r?.lamp?.applied??r?.ink;
  const motor=r?.motor;
  const outY=h-52;
  const ledLevel=Math.max(...(light?.rgb??[0]))/255;
  const panelLevel=Math.max(...(light?.color??[0]))/255;
  for(let i=0;i<3;i++){
    const x=(i+.5)*w/3;
    wire([[mid+(i-1)*w*.12,cy+gap*3],[mid+(i-1)*w*.12,h-113],[x,h-95],[x,h-87]],i===0?motor/255:i===1?ledLevel:b.i?0:panelLevel);
  }
  const ox=w/6;
  if(pulses&&motor)bloom(c,ox,outY,39,col,.48*motor/255);
  c.lineWidth=4;
  for(const [amount,color] of [[1,grid],[(motor??0)/255,col]]){
    c.strokeStyle=color;c.beginPath();c.arc(ox,outY,23,.78*Math.PI,(.78+1.44*amount)*Math.PI);c.stroke();
  }
  text(num(motor,0),ox,outY,white,15,'center',true);
  text('MOTOR',ox,h-14,soft,11);
  const rgb=v=>'#'+v.map(x=>Math.max(0,Math.round(x)).toString(16).padStart(2,'0')).join('');
  const lamp=(x,y,arr)=>{
    const fill=arr?rgb(arr):'#152838';
    halo(x,y,28,fill,.78);dot(x,y,13,'#7693a2',.7);dot(x,y,12,fill);
    dot(x-4,y-4,2.4,white,.48);
  };
  lamp(mid-15,outY,light?.rgb?.slice(0,3));
  lamp(mid+15,outY,light?.rgb?.slice(3,6));
  text(r?.lamp?.error?'LED ERROR':r?.lamp?.applied?'LED SENT':'LED INTENT',mid,h-14,soft,10);
  const px=w*5/6;
  if(!b.i){
    if(pulses&&panelLevel)bloom(c,px,outY,38,rgb(light.color),panelLevel*.6);
    const lit=new Set(),a=light?.line;
    if(a){
      const count=Math.max(Math.abs(a[0]-a[2]),Math.abs(a[1]-a[3]));
      for(let j=0;j<=count;j++)lit.add(Math.round(a[0]+(a[2]-a[0])*j/(count||1))+8*Math.round(a[1]+(a[3]-a[1])*j/(count||1)));
    }
    for(let j=0;j<64;j++){
      const x=px+(j%8-3.5)*6,y=outY+(Math.floor(j/8)-3.5)*6;
      const color=lit.has(j)&&light?.color?rgb(light.color):'#30475c';
      dot(x,y,2.3,color);
      if(lit.has(j)){halo(x,y,7,color,.8);dot(x,y,1,white,.45);}
    }
    text('MATRIX',px,h-14,soft,11);
  }else{
    dot(px,outY,23,grid);dot(px,outY,22,'#0c1a28');
    const angle=r?.heading;
    if(Number.isFinite(angle)){
      const dx=-Math.sin(angle),dy=-Math.cos(angle);
      line([[px-dx*13,outY-dy*13],[px+dx*18,outY+dy*18]],col,2);
      dot(px+dx*18,outY+dy*18,3,col);
    }
    text('HEADING',px,h-14,soft,11);
  }
  const write=latest(rows,a=>a.chorus?.outcome);
  const last=write?.context;
  const leaf=latest(rows,a=>a.chorus?.leaf);
  b.$('action').textContent=(r?.action??'idle').toUpperCase();
  b.$('cell').textContent=last?'Last write · cell '+write.address+' · '+num(last.rate*100,1)+'%':leaf==null?'Awaiting memory':'Cell '+leaf+' · '+(latest(rows,a=>a.chorus?.leaf!=null?a.chorus.visits:null)??0)+' visits';
  if(last)b.$('cell').title='Reach per effort '+num(last.measured,3)+' · forecast '+num(last.forecast,3)+' · credit '+num(last.credit,3);
  else b.$('cell').title='';
  if(b.hover){
    const [x,y]=b.hover;
    if(y<77){
      const axis=k=>['x','y','z'].map(j=>num(r?.[k]?.[j],1)).join(' / ');
      return x<w/3?'Acceleration XYZ  '+axis('acceleration')+' g':x<w*2/3?'Gyro XYZ  '+axis('gyroscope')+' °/s':'Pitch '+num(r?.attitude?.pitch,1)+'° · Roll '+num(r?.attitude?.roll,1)+'°';
    }
    if(y>h-95)return 'Motor '+num(motor,0)+' / 255 · '+(light?.rgb?.join(' ')??'No light packet');
    const near=points.map(a=>({...a,d:Math.hypot(x-a.p[0],y-a.p[1])})).sort((a,b)=>a.d-b.d)[0];
    if(near&&near.d<16&&field){
      c.strokeStyle=white;c.lineWidth=1;c.beginPath();c.arc(...near.p,8,0,7);c.stroke();
      return b.name+' · XYZ '+[near.x,near.y,near.z].join(' / ')+' · displacement ≈ '+(near.val*field[0]).toPrecision(3);
    }
  }
}
function path(){
  const {w,h,c,line,dot,text,halo}=surface(byId('path'));
  if(w<80||h<80)return;
  const all=boards.flatMap(b=>b.view).filter(a=>a.position);
  const pts=all.map(a=>[-a.position[1],-a.position[0]]);
  const bounds=[0,1].map(i=>[Math.min(0,...pts.map(p=>p[i])),Math.max(0,...pts.map(p=>p[i]))]);
  const k=Math.min(...bounds.map(([a,b],i)=>((i?h:w)-76)/Math.max(.15,b-a)));
  const [ox,oy]=bounds.map(([a,b],i)=>((i?h:w)-(a+b)*k)/2);
  const mag=10**Math.floor(Math.log10(35/k));
  const step=[1,2,5,10].find(n=>n*mag*k>=35)*mag;
  byId('scale').textContent=Number((step*100).toPrecision(2))+' cm / grid';
  halo(ox,oy,Math.max(w,h)*.8,'#235077',.28);
  for(let x=ox%(k*step);x<w;x+=k*step)line([[x,0],[x,h]],grid,1,.36);
  for(let y=oy%(k*step);y<h;y+=k*step)line([[0,y],[w,y]],grid,1,.36);
  c.setLineDash([3,5]);
  line([[ox,0],[ox,h]],'#67829a');line([[0,oy],[w,oy]],'#67829a');
  for(let j=1;j<=4;j++){c.beginPath();c.arc(ox,oy,k*step*j,0,7);c.strokeStyle='#4b759955';c.stroke();}
  c.setLineDash([]);
  line([[ox-5,oy],[ox+5,oy]],white,2);line([[ox,oy-5],[ox,oy+5]],white,2);
  text('0',ox-11,oy+12);
  for(const b of boards){
    const arr=b.view.filter(r=>r.position);
    const xy=r=>[ox-r.position[1]*k,oy-r.position[0]*k];
    const col=b.color;
    for(let i=1;i<arr.length;i++){
      const a=arr[i-1],r=arr[i];
      if(r.t-a.t>.5||r.reconnected)continue;
      const p=xy(a),q=xy(r);
      line([p,q],col,5,.075);line([p,q],col,1.8,.26+.74*i/arr.length);
      if(r.action==='ask')dot(...q,2.4,col,.82);
    }
    const last=arr.at(-1);
    if(!last)continue;
    const [x,y]=xy(last);
    halo(x,y,25,col,.45);dot(x,y,10,'#081622');
    if(b.i){
      c.save();c.translate(x,y);c.rotate(Math.PI/4);c.fillStyle=col;c.fillRect(-6,-6,12,12);c.restore();
    }else dot(x,y,7,col);
    text(b.name,x+(x>w-60?-16:16),y,col,12,x>w-60?'right':'left',true);
  }
  if(!all.length)text('Awaiting locator data',w/2,h/2+28,soft,12);
  for(const b of boards){
    const p=b.view.at(-1)?.position;
    if(p)text(b.name+' '+num(p[0])+' F  '+num(p[1])+' L',b.i?w-10:10,h-13,b.color,10,b.i?'right':'left');
  }
}
function balance(){
  const el=byId('balance');
  if(!el.clientWidth)return;
  const s=surface(el),{text,w,line}=s;
  for(const [x,t] of [[.23,'LEFT'],[.47,'RIGHT'],[.79,'JOINT']])text(t,w*x,9,soft,10);
  for(const b of boards){
    const vote=latest(b.view,r=>r.vote);
    const y=30+26*b.i;
    text(b.name,1,y,b.color,12,'left',true);
    for(const [j,label] of ['L','R'].entries())text(vote?.private?.[j]??'—',w*(.23+.24*j),y,white,12);
    text('→',w*.62,y,soft);text(vote?.joint??'—',w*.79,y,b.color,12,'center',true);
  }
  line([[0,72],[w,72]],grid,1,.7);
  for(const [i,t] of ['common','opposed'].entries()){
    const x=i*w/2;
    text(t.toUpperCase(),x+2,86,soft,10,'left');
    const scale=Math.max(.001,...boards.flatMap(b=>b.view.slice(-55).map(r=>r.wave?.[t]??0)));
    for(const b of boards)spark(s,b.view,a=>a.wave?.[t],x+2,117,w*.46,22,b.color,scale);
  }
}
function paint(now){
  requestAnimationFrame(paint);
  if(now-lastPaint<48)return;
  const isSim=source==='simulation';
  byId('rate').hidden=!isSim;
  const traces=isSim?sim??empty:held??Object.fromEntries(boards.map(b=>[b.key,b.rows]));
  const lists=Object.values(traces).filter(a=>a.length);
  // Align live streams on receipt, even when one robot starts later.
  const base=lists.length&&!isSim?Math.min(...lists.map(a=>(a[0].at??a[0].t)-a[0].t)):0;
  const time=r=>(r.at??r.t)-base;
  start=lists.length?Math.min(...lists.map(a=>time(a[0]))):0;
  end=lists.length?Math.max(...lists.map(a=>time(a.at(-1)))):0;
  if(!paused){
    if(isSim){
      exampleTime+=playRate*Math.min(.2,(now-lastPaint)/1000);
      if(exampleTime>end)exampleTime=start;
      cursor=exampleTime;
    }else cursor=end;
  }
  lastPaint=now;
  let tip='';
  for(const b of boards){
    const rows=traces[b.key];
    b.view=rows.filter(r=>time(r)<=cursor+.0001);
    tip=machine(b)||tip;
  }
  path();balance();
  byId('tip').textContent=tip||(pulses?'Violet is negative. Glows trail up to 0.48 s. Tap a pulse below to inspect.':(net<3?'L and R feed the shared center. ':'Light '+(net===3?'L':'R')+' drives the shared LEDs. ')+'Brightness is relative. Violet is negative.');
  byId('time').value=end===start?0:(cursor-start)/(end-start)*1000;
  byId('clock').value=num(cursor,1)+' / '+num(end,1)+' s';
  byId('mode').textContent=(paused?'Frozen · ':'')+(isSim?'Simulation':!online?'Offline':boards.some(b=>b.busy)?'Live':end?'Last samples':'Standby');
  byId('edge').lastChild.textContent=isSim?'Replay':'Latest';
  byId('caption').textContent=isSim?'Simulated Cord · no hardware':'Display only · Esc stops both';
}
async function request(action){
  if(restarting)return;
  const n=++seq;
  try{
    const r=await fetch(action?'/action':'/view?'+boards.map(b=>b.sequence).join(','),action?
      {method:'POST',headers:{'X-Chronos':token},body:action}:{cache:'no-store'});
    if(r.status===403){location.reload();return;}
    const s=await r.json();
    if(n!==seq)return;
    if(!r.ok||!s.yin)throw Error(s.error||'Waiting for twin server');
    scanning=s.scanning;online=true;
    byId('notice').textContent=scanning?'Scanning…':s.error;
    boards.forEach(b=>b.update(s[b.key]));
    if(boards.some(b=>b.busy)&&source!=='live')showLive();
    sync();
    if(!initialized){
      initialized=true;
      if(boards.every(b=>!b.busy&&!b.rows.length))byId('example').click();
    }
  }catch(e){
    if(n!==seq)return;
    if(!action)online=false;
    sync();byId('notice').textContent=online?e.message:'Dashboard offline · retrying';
  }
}
byId('restart').onclick=async()=>{
  if(restarting)return;
  restarting=true;++seq;
  byId('restart').disabled=true;
  byId('notice').textContent='Stopping both and restartingâ€¦';
  try{
    const r=await fetch('/action',{method:'POST',headers:{'X-Chronos':token},body:'restart'});
    if(!r.ok){
      restarting=false;byId('restart').disabled=false;
      if(r.status===403)location.reload();
      else byId('notice').textContent=(await r.json()).error||'Restart failed';
      return;
    }
  }catch{} // The old process might already have closed its socket.
  const start=Date.now();
  for(;;){
    await new Promise(resolve=>setTimeout(resolve,750));
    try{
      const page=await fetch('/',{cache:'no-store',signal:AbortSignal.timeout(3000)});
      if(page.ok&&!(await page.text()).includes(token)){location.reload();return;}
    }catch{}
    if(Date.now()-start>30000){
      byId('notice').textContent='Waiting for server. If it stays offline, open Chronos-Page.cmd.';
    }
  }
};
byId('scan').onclick=()=>{showLive();request('scan');};
byId('both').onclick=()=>request('both:'+boards[0].$('device').value+':'+boards[1].$('device').value);
byId('halt').onclick=()=>request('stop');
document.addEventListener('keydown',e=>{if(e.key==='Escape')request('stop');});
async function poll(){await request();setTimeout(poll,scanning||boards.some(b=>b.busy)?200:1000);}
poll();

requestAnimationFrame(paint);
