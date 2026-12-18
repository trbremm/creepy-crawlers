// Live readout of the trained fields. The scene keeps food and wind private
// until Quill reaches a sensor. The animation interpolates between decisions.
(()=>{
  const el=id=>document.getElementById(id);
  const dialog=el('forkLab'), c=el('forkMap'), g=c.getContext('2d'), P=Pyro.kit(g);
  const home=[360,234], nodes=[[130,363],[590,363],[116,157],[604,157],[360,82],home];
  const names=['West','East','Pine','Fern','Ridge','Nest'];
  let wind=0, food=1, brain, sense, path, motor, start, frame, finished, caption, resume;
  function decide(){
    motor=brain.fire(sense,el('forkFull').checked?0:1).motor;
    path.push(names[motor]);
    el('forkPath').textContent=path.join('  →  ');
    caption=['Heading west','Heading east','Testing the air at the pine','Testing the air at the fern','Climbing to feel the wind','Resting in the nest'][motor];
    el('forkNow').textContent=caption;
  }
  function launch(){
    cancelAnimationFrame(frame);
    const rec=window.FORK_PUPIL;
    brain=new QuillFork(rec.card,1,el('forkSteep').checked?rec.rough:rec.normal);
    sense=[0,1+wind,3+food][el('forkHint').selectedIndex];
    path=[]; finished=false;
    start=performance.now();
    decide(); draw(start);
  }
  function arrive(){
    if(motor<2 || motor===5 || path.length===5){
      finished=true;
      el('forkNow').textContent=motor===5?'Full belly. No climb.':motor===food?'Found the berry.':'An empty patch. The berry was '+names[food].toLowerCase()+'.';
    }else{
      // The playable room uses a conflicting decoy to expose mistakes.
      sense=motor===4?1+wind:3+(motor-2===wind?food:1-food);
      el('forkNow').textContent=motor===4?'Wind from the '+names[wind+2].toLowerCase()+'.':'Scent to the '+names[sense-3].toLowerCase()+'.';
    }
  }
  function label(text,x,y){
    g.fillStyle='#422813';g.textAlign='center';g.font='bold 22px Georgia';g.fillText(text,x,y);
  }
  function bug(x,y,a,t){
    g.save();g.translate(x,y);g.rotate(a);
    for(const side of [-1,1]){
      for(let j=-1;j<2;j++){
        const gait=4*Math.sin(t*.022+Math.PI*(j+(side>0?1:0)));
        P.leg([[j*6,side*4],[j*11+gait,side*15],[j*16+gait,side*22]],1.5);
      }
      P.line([[12,side*3],[19,side*6],[26,side*(11+2*Math.cos(t*.012))]]);
    }
    P.ball(-7,0,12,{ry:8}); P.seg(-17,0,0,0);
    P.ball(4,0,7);P.ball(12,0,5);
    for(const side of [-1,1])P.knot(14,side*2,1.7);
    g.restore();
  }
  function draw(now){
    if(!dialog.open)return;
    const t=Math.max(0,(now-start)/990);
    if(t>=1 && !finished && !arrived){arrived=true;arrive();}
    if(t>2.45 && !finished){arrived=false;start=now;decide();frame=requestAnimationFrame(draw);return;}
    g.save();g.scale(2,2);P.ground(720,440,44);
    for(let i=0;i<190;i++){
      const x=720*Pyro.hn(i+80), y=440*Pyro.hn(i+250);
      if(Math.hypot(x-360,y-225)<150)continue;
      P.seg(x,y,x+2,y-5,{a:.16}); P.seg(x,y,x-3,y-3,{a:.13});
    }
    nodes.slice(0,5).forEach(([x,y],i)=>{
      const lit=path.includes(names[i]);
      g.save();g.translate(...home);g.rotate(Math.atan2(y-home[1],x-home[0]));
      const len=Math.hypot(x-home[0],y-home[1]);
      for(let j=25;j<len-25;j+=10)P.knot(j,Math.sin(j*.35)*2,lit?2.6:1.6,lit ? .85 : .34);
      g.restore();
      P.circle(x,y,29,{a:.55});P.circle(x,y,33,{a:.28});
      if(i<2){
        for(let j=0;j<5;j++)P.ball(x-16+j*8,y+5,7,{ry:4});
        if(finished && i===food){
          g.fillStyle='#b14824';g.beginPath();g.arc(x,y-8,11,0,7);g.fill();P.circle(x,y-8,11);
        }
      }else if(i===2){
        P.seg(x,y+21,x,y-22);
        for(let k=1;k<=5;k++) P.line([[x-3*k,y-18+7*k],[x,y-26+7*k],[x+3*k,y-18+7*k]],{w:2});
      }else if(i===3){
        P.seg(x-8,y+21,x+6,y-21);
        for(let k=0;k<6;k++)for(const d of [-1,1])
          P.line([[x+4-2*k,y-15+6*k],[x+4-2*k+d*12,y-18+6*k],[x+4-2*k+d*14,y-24+6*k]],{w:2});
      }else{
        P.line([[x-23,y+12],[x-8,y-16],[x+1,y-2],[x+9,y-12],[x+23,y+12]],{w:2});
        P.hatch(x-15,y+4,30,7);
      }
      label(i===4 && el('forkSteep').checked?'Steep ridge':names[i],x,y+(i>=2?-43:53));
    });
    P.stipple(...home,32);P.circle(...home,33);
    if(sense>0){
      const target=nodes[sense<3?sense+1:sense-3];
      const px=360+(target[0]-360)*.55,py=234+(target[1]-234)*.55;
      P.arrow(360,234,px,py);
      label(sense<3?'Wind':'Scent',px,py+27);
    }
    const u=finished || t<1.46?Math.min(1,t):Math.max(0,2.45-t);
    const r=(1-Math.cos(Math.PI*u))/2;
    const dx=nodes[motor][0]-360,dy=nodes[motor][1]-234;
    bug(360+dx*r,234+dy*r,Math.atan2(dy,dx)+(t>=1.46&&!finished?Math.PI:0),now);
    g.restore();
    if(!finished)frame=requestAnimationFrame(draw);
  }
  let arrived=false;
  function play(){arrived=false;launch();}
  el('forkOpen').onclick=()=>{
    resume=el('pause').getAttribute('aria-pressed')!=='true';
    if(resume)el('pause').click();
    dialog.showModal();play();
  };
  dialog.onclose=()=>{cancelAnimationFrame(frame);if(resume)el('pause').click();};
  el('forkClose').onclick=()=>dialog.close();
  el('forkAgain').onclick=play;
  el('forkWind').onclick=()=>{wind=1-wind;play();};
  el('forkFood').onclick=()=>{food=1-food;play();};
  for(const id of ['forkSteep','forkHint','forkFull'])el(id).onchange=play;
})();
