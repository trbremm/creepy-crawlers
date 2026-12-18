/* Run the local three-layer rule in the browser. No saved answers. */
(() => {
  const el = id => document.getElementById(id);
  const {studies,groups} = JSON.parse(el('body-data').textContent);
  const keys = Object.keys(studies).sort(), w=keys.length, h=groups.length, plane=w*h;
  groups.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
  const start=el('source'), question=el('question'), cut=el('cut'), time=el('step');
  for (const k of keys) start.add(new Option(studies[k],k));
  for (const g of groups) question.add(new Option(g.question,g.id));
  if (keys.includes('site-antennae')) start.value='site-antennae';
  if (groups.some(g=>g.id==='side-pressure')) question.value='side-pressure';
  const ports=groups.map(g=>g.members.map(m=>keys.indexOf(m)));
  const ctx=el('trial').getContext('2d'), pen=Pyro.kit(ctx);
  const dist=new Int32Array(3*plane);
  let launch, row, end;
  function run(){
    row=question.selectedIndex;
    launch=keys.indexOf(start.value);
    const contact=new Uint8Array(plane);
    ports.forEach((xs,y)=>{
      if (!cut.checked || y!==row) for (const x of xs) contact[y*w+x]=1;
    });
    const q=[launch];
    dist.fill(-1);
    dist[launch]=0;
    for(let i=0;i<q.length;i++){
      const n=q[i], a=n%plane, x=a%w, y=Math.floor(a/w), z=Math.floor(n/plane);
      const send=j=>{if(dist[j]<0){dist[j]=dist[n]+1;q.push(j);}};
      if(z===0){
        if(y>0)send(n-w);
        if(y<h-1)send(n+w);
      }else if(z===2){
        if(x>0)send(n-1);
        if(x<w-1)send(n+1);
      }else{
        send(a);send(a+2*plane);
      }
      if(z!==1 && contact[a])send(a+plane);
    }
    end=dist[q[q.length-1]];
    time.max=end;time.value=end;
    el('test').textContent=groups[row].check;
    el('destinations').replaceChildren();
    for(const k of groups[row].members){
      const a=document.createElement('a');
      a.href=k+'.html'; a.textContent=studies[k];
      const li=document.createElement('li');li.append(a);el('destinations').append(li);
    }
    draw();
  }
  function draw(){
    const t=Number(time.value);
    const on=n=>dist[n]>=0 && dist[n]<=t;
    const pos=(x,y,z)=>[238+570*x/(w-1)-154*y/(h-1),446+62*x/(w-1)+101*y/(h-1)-164*z];
    ctx.reset();
    pen.ground(900,690,21);
    const line=(a,b,color,width)=>{
      ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);
      ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
    };
    const muted='#67412530', live='#265c67', red='#ac4219';
    const missing=[];
    for(let x=0;x<w;x++){
      let first=-1,last=-1;
      for(let y=0;y<h;y++)if(on(y*w+x)){if(first<0)first=y;last=y;}
      line(pos(x,0,0),pos(x,h-1,0),muted,1);
      if(first<0)missing.push(keys[x]);
      else line(pos(x,first,0),pos(x,last,0),x===launch?red:live,x===launch?5:1.2);
    }
    for(let y=0;y<h;y++){
      line(pos(0,y,2),pos(w-1,y,2),muted,1);
      for(let x=1;x<w;x++)if(on(2*plane+y*w+x)&&on(2*plane+y*w+x-1))
        line(pos(x-1,y,2),pos(x,y,2),live,1.3);
    }
    ports.forEach((xs,y)=>{
      if(y===row)return;
      for(const x of xs){
        const lit=on(plane+y*w+x);
        line(pos(x,y,0),pos(x,y,2),lit?'#75412145':muted,1);
        ctx.fillStyle=lit?live:'#a79575';
        ctx.beginPath();ctx.arc(...pos(x,y,1),2.6,0,7);ctx.fill();
      }
    });
    line(pos(0,row,2),pos(w-1,row,2),red,4);
    for(const x of ports[row]){
      for(const z of [0,2]){
        line(pos(x,row,z),pos(x,row,cut.checked?(z?1.28:.72):1),red,5);
        pen.ball(...pos(x,row,z),7,{wash:Pyro.tint('ember',.88)});
      }
    }
    pen.ball(...pos(launch,0,0),10,{wash:Pyro.tint('ember',.9)});
    const summary=(w-missing.length)+' of '+w+' studies reached';
    pen.label(summary,42,61,{bold:true,size:37});
    pen.label('Questions',42,139,{size:25});
    pen.label('Contacts',30,338,{size:24});
    pen.label('Studies',42,634,{size:25});
    pen.label(cut.checked?'Cut':'Joined',852,640,{size:27,align:'right',bold:true});
    el('reading').textContent=summary+' · step '+t+' of '+end;
    el('quiet').textContent=missing.length?missing.map(k=>studies[k]).join(' · '):'Every study received the pulse.';
  }
  start.onchange=question.onchange=cut.onchange=run;
  time.oninput=draw;
  el('restore').onclick=()=>{cut.checked=false;run();};
  run();
})();
