'use strict';
const $ = id => document.getElementById(id);
const canvas = $('board'), ctx = canvas.getContext('2d'), pen = Pyro.kit(ctx);
ctx.scale(2,2);
let bits=[0,0,0], scale=1, providers=[], link=null, serial=0, enabled=true;
let result, saved, grown, index=0, start=0, paused=false, progress=0;
const names='xyzwv';
function button(label, fn, parent,pressed){
  const b=document.createElement('button');
  b.className='cc-btn'; b.textContent=label; b.onclick=fn;
  if(pressed!==undefined)b.setAttribute('aria-pressed',pressed);
  parent.append(b);
}
let visible=[];
function examine(){
  const local=$('lens').value, p=providers.find(p=>p.id===local);
  const a=bits[0]^bits[scale===1?1:3];
  const reply=result.events.findLast(e=>e.kind==='reply');
  const heard=link ? reply.output : result.value==null?'—':a;
  const info={
    all:'The socket tests replies when the direct answer fails. Pause and step through the last exchange. Select a name to inspect its genome.',
    A:'Genome 0110 · XOR. I see '+bits[0]+' and '+bits[scale===1?1:3]+'. I send '+a+'.',
    B:'Genome 0111 · OR. I hear '+heard+' and '+bits.at(-1)+'. Either one can light me.',
    socket:scale===1?'I can test the two bits. A bond needs both trials to pass.':'I can test all eight triples.'
  };
  $('description').textContent=info[local]??(p? p.name+' · genome '+JSON.stringify(p.gene)+' · '+(p.offer?'offers translation':'no offer'):'');
  const log=$('trace'); log.replaceChildren();
  $('score').textContent=local==='all'?'Answer '+(result.value??'—')+' · target '+result.goal+' · spent '+result.cost+' / 32':local+' · local view';
  visible=[];index=0;
  if(local==='A')visible.push({kind:'send',input:[bits[0],bits[scale===1?1:3]],output:a});
  if(local==='B')visible.push({kind:'receive',input:[heard,bits.at(-1)],output:result.value});
  for(const e of result.events){
    if(local==='all')visible.push(e);
    if(p && e.id===p.id && ['ask','reply','decline'].includes(e.kind))visible.push(e);
    if(local==='socket'&&e.kind==='direct')visible.push({kind:e.output===result.goal?'Direct accepted':'Direct failed'});
    if(local==='socket'&&e.kind!=='direct')visible.push(e.kind==='bind'?{kind:'bind',id:e.id}:e);
  }
  for(const e of visible){
    const li=document.createElement('li');
    li.textContent=describe(e)+(local==='all'?' · spent '+e.cost:''); log.append(li);
  }
  if(!log.childElementCount)log.textContent='No exchange in view.';
}
function describe(e){
  if(!e)return 'Quiet';
  return [e.kind,e.id,e.input?.join(''),e.output==null?'':'→ '+e.output].filter(Boolean).join(' ');
}
function run(){
  result=Colony.run({bits,providers,price:+$('price').value,budget:32,link,scale,mode:enabled?'probe':'off'});
  link=result.link;
  index=0; progress=0; start=performance.now();
  $('bits').replaceChildren();
  bits.forEach((v,i)=>button(names[i]+' = '+v,()=>{bits[i]^=1;run()},$('bits'),!!v));
  $('goal').textContent=scale===1?'B should light when x and y agree, or when z is on.':'A now compares x and w. Its answer joins y and z inside the copy. The outer B also listens to v.';
  $('rate').textContent=$('price').value+' · budget 32';

  $('talk').textContent='Messages '+(enabled?'on':'off');
  $('talk').setAttribute('aria-pressed',enabled);
  $('binding').textContent=link?'Bound to '+link+'. Change a bit to use the bond.':'No bond yet.';
  $('cut').disabled=!link; $('compile').disabled=!result.genome||!link||scale===2;
  $('kind').disabled=scale===2; $('add').disabled=scale===2||providers.length>=5;
  const lens=$('lens'), old=lens.value;
  lens.replaceChildren(new Option('Whole colony','all'),new Option('A only','A'),new Option('Socket only','socket'),new Option('B only','B'));
  const box=$('residents'); box.replaceChildren();
  if(!providers.length)box.textContent='No neighbours in reach.';
  for(const p of providers){
    lens.add(new Option(p.id+' only',p.id));
    const row=document.createElement('div'); row.className='cc-row'; box.append(row);
    button(p.id+' · '+p.name,()=>{lens.value=p.id; examine()},row);
    button(p.online?'Disable':'Enable',()=>{p.online=!p.online;run()},row);
    button('Remove',()=>{providers=providers.filter(q=>q!==p);run()},row);
  }
  if([...lens.options].some(o=>o.value===old))lens.value=old;
  $('grow').disabled=!saved; $('expand').disabled=$('reuse').disabled=!grown;
  $('copy').textContent=grown?'Regrown copy · '+copyInputs().join('')+' → '+Colony.read(grown,copyInputs()):saved?'Saved. Regrow to run it separately.':'Waiting for a compiled bond.';
  if(grown&&$('tree').textContent.includes('→'))$('tree').textContent=expand(grown);
  examine();
}
$('lens').onchange=examine;
$('add').onclick=()=>{
  const kind=$('kind'), gene=kind.value.length===2?kind.value:'10';
  providers.push({id:'P'+(++serial),name:kind.selectedOptions[0].text.split(' ·')[0],gene,offer:gene!=='01',online:true});
  run();
};
$('cut').onclick=()=>{providers.find(p=>p.id===link).online=false;run()};
$('search').onclick=()=>{link=null;run()};
$('price').oninput=run;
$('talk').onclick=()=>{enabled=!enabled;run()};
$('reset').onclick=()=>location.reload();
$('compile').onclick=()=>{saved=structuredClone(result.genome);grown=null;$('tree').textContent=JSON.stringify(saved);$('grow').disabled=false;$('expand').disabled=$('reuse').disabled=true;$('copy').textContent='Saved. Regrow to run it separately.'};
$('grow').onclick=()=>{grown=structuredClone(saved);run()};
function copyInputs(){return scale===1?bits:[bits[0]^bits[3],bits[1],bits[2]]}
function expand(t,indent=''){
  return Array.isArray(t)?indent+t[0]+' → '+Colony.read(t,copyInputs())+'\n'+t.slice(1).map(s=>expand(s,indent+'    ')).join('\n'):indent+t+' = '+copyInputs()[names.indexOf(t)];
}
$('expand').onclick=()=>{$('tree').textContent=expand(grown)};
$('reuse').onclick=()=>{
  scale=2; if(bits.length===3)bits.push(0,0);
  providers=[{id:'C',name:'Copy',gene:structuredClone(grown),offer:true,online:true}];
  link=null;run();
};
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Play':'Pause';start=performance.now()-progress*950};
$('step').onclick=()=>{if(!paused)$('pause').click();index=(index+1)%Math.max(1,visible.length);progress=.5};
function label(s,x,y,size=23){
  pen.label(s,x,y,{align:'center',size,bold:true});
}
function beetle(x,y,r,color,turn,t){
  ctx.save();ctx.translate(x,y);ctx.rotate(turn);ctx.scale(r,r);
  pen.smudge(5,12,53,43,{a:.23});
  for(const side of [-1,1]){
    for(let i=-1;i<=1;i++){
      const d=Math.sin(t+i+side)*3;
      pen.leg([[side*16,i*14],[side*(40-5*i*i),i*30-7],[side*(55+d),i*41+7],[side*(60+d),i*42+6]],[3,2.4,1,.6]);
    }
    pen.curve([[side*6,-34],[side*12,-54],[side*30,-53+Math.cos(t)*4]]);
  }
  pen.ball(0,-29,14,{wash:Pyro.tint('rust')});
  for(let s of [-1,1]){
    pen.knot(s*7,-35,3);
    pen.ball(s*12,6,14,{ry:31,wash:Pyro.tint(color,.42)});
    for(let j=0;j<4;j++)pen.knot(s*(9+j%2*7),j*11-10,3);
  }
  pen.ball(0,-17,20,{ry:10,wash:Pyro.tint('clay')});ctx.restore();
}
function draw(now){
  if(!paused){
    progress=(now-start)/950;
    if(progress>=1){index=(index+1)%Math.max(1,visible.length);start=now;progress=0}
  }
  const e=visible[index], t=paused?0:now/510;
  const caption='Replay · '+describe(e);
  if($('event').textContent!==caption)$('event').textContent=caption;
  pen.ground(720,440,13);
  pen.thread([30,228],[690,228]);
  const local=$('lens').value;
  if(local!=='all'){
    label(local+' · local view',360,73,30);
    beetle(360,202,1.58,'sea',0,t);
    label(describe(e),360,364,31);
    requestAnimationFrame(draw);return;
  }
  const a=bits[0]^bits[scale===1?1:3];
  label('A  ·  XOR',106,42,28); label('B  ·  OR',614,42,28);
  label(scale===1?'Turn my bit over':'Find a colony',360,42,26);
  for(const x of [165,407])pen.thread([x,120],[x+148,120],{w:2,a:.8});
  label('→ '+a,240,102,28);label('→',480,102,32);
  beetle(106,122,1,'sea',Math.PI/2,t);
  beetle(614,122,1,result.value?'moss':'ochre',-Math.PI/2,t);
  label('x '+bits[0]+'  ·  '+(scale===1?'y '+bits[1]:'w '+bits[3]),106,210);
  label((scale===1?'z ':'v ')+bits.at(-1)+'  ·  out '+(result.value??'—'),614,210);
  if(!providers.length)label(enabled&&result.value==null?'Wanted · a translator':enabled?'Direct signal works':'Messages off',360,337,28);
  providers.forEach((p,i)=>{
    const x=360+(i-(providers.length-1)/2)*138;
    const active=p.id===link;
    if(enabled&&p.online)pen.thread([360,153],[x,320],{w:active?3:1,a:active?.8:.4,sag:0});
    if(e?.id===p.id&&['ask','reply','decline'].includes(e.kind)){
      const f=e.kind==='ask'?progress:1-progress;
      pen.ball(360+(x-360)*f,153+167*f,10,{wash:Pyro.tint('ember',.75)});
    }
    ctx.save();if(!p.online)ctx.globalAlpha=.35;
    beetle(x,323,.78,active?'moss':'plum',0,t+i);ctx.restore();
    label(p.id+' · '+(p.online?(scale===2?'copy':p.gene):'off'),x,402,24);
  });
  pen.ball(360,120,45,{wash:Pyro.tint(link?'moss':'ember',.28)});
  label(link||'?',360,132,38);
  requestAnimationFrame(draw);
}
run();requestAnimationFrame(draw);
