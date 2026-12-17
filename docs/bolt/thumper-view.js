'use strict';
function mountThumper() {
  const $=id=>document.getElementById(id);
  const board=$('map'), c=board.getContext('2d'), ink=Pyro.kit(c);
  const seek=$('seek'), pauseButton=$('pause'), result=$('result');
  const tube=$('sleeve').getContext('2d'), etch=Pyro.kit(tube);
  tube.scale(2,2);
  let ear=Helix.steering();
  const notes={
    wound:'Every delayed sample lands one rail farther around the ring. Try reflecting the spiral.',
    mirror:'One reflection reverses phase. A step toward the thumper now sounds like a step away.',
    twice:'Two reflections restore the original wiring. Compare the stops with Spiral.',
    straight:'All five samples meet on one rail. A steady 10 Hz cycle cancels here.'
  };
  function drawEar(f) {
    etch.ground(480,126);
    const side=({x,y},z)=>[35+z*67+14*x,51-34*y];
    const end=({x,y})=>[406+35*x,51-35*y];
    const load=k=>f?.pressure[k]??0;
    for (const z of [0,1,2,3,4]) etch.circle(...side({x:0,y:0},z),14,{ry:34,a:.29});
    etch.circle(406,51,35);
    ear.rails.forEach((rail,k)=>{
      const v=load(k),col=v<0?'#ab4315':'#205b6c';
      etch.line([side(rail,0),side(rail,4)],{w:1.2,a:.4});
      etch.ball(...end(rail),3+Math.min(6,Math.abs(v)*9),{fill:v?col:'#f7ecd6'});
    });
    const pins=ear.pins.map(p=>side(p,p.z));
    etch.line(pins,{w:2.6});
    pins.forEach(([x,y],j)=>{
      const k=ear.pickup.contacts[j],v=load(k);
      etch.ball(x,y,5,{fill:v===0?'#f7ecd6':v<0?'#ab4315':'#205b6c'});
    });
    if (f) {
      const {i,q}=f.arrow, gain=29/Math.max(.35,Math.hypot(i,q));
      if (Math.hypot(i,q)*gain>2) etch.arrow(406,51,406+i*gain,51-q*gain,{w:2});
    }
    etch.knot(406,51,2);
    tube.fillStyle='#552d16';tube.textAlign='center';tube.font='15px Georgia';
    for(let j=0;j<5;j++) tube.fillText(j?20*j+' ms':'Now',35+j*67,111);
    tube.fillText('End view',406,111);
  }
  const scope=$('spectrum').getContext('2d'), paper=Pyro.kit(scope);
  scope.scale(2,2);
  const examples={
    aligned:'Two sources share 12 and 24 Hz. Their expected harmonics account for both peaks.',
    missing:'Without 4 Hz the model mistakes its 8 Hz overtone for another source.',
    opposed:'At 12 Hz the waves partly cancel. The model still expects them to add.',
    live:'The thumper swells once per second. Its sidebands need not be separate sources.'
  };
  function spectrum() {
    if (!$('wide').firstElementChild.open) return;
    const mode=$('example-ear').value;
    const raw=mode==='live'?frames[Math.floor(cursor)]?.spectrum:Harmonics.example(mode);
    $('ear-note').textContent=raw?examples[mode]:'Plant a thumper or try a pair of tones.';
    paper.ground(360,170);
    scope.font='13px Georgia';
    scope.fillStyle='#552d16';
    scope.fillText('Heard',8,15);
    scope.fillText('After harmonic subtraction',8,86);
    if(!raw) return;
    const residual=Harmonics.lattice(raw,true);
    const scale=35/Math.max(.05,...raw,...residual.map(Math.abs));
    for (let k=1;k<=24;k++) {
      const x=10+(k-1)*14.5;
      scope.fillStyle='#55331d';
      scope.fillRect(x,54,10,-raw[k]*scale);
      if(k===1||k%4===0) scope.fillText(String(k),x,67);
      scope.fillStyle=residual[k]<0?'#ab4315':'#2e6459';
      scope.fillRect(x,126,10,-residual[k]*scale);
    }
    paper.seg(7,126,353,126);
  }
  $('wide').firstElementChild.ontoggle=spectrum;
  $('example-ear').onchange=spectrum;
  const point=f=>f.pos.map(m=>m*240);
  const dial=$('bands').getContext('2d'), pen=Pyro.kit(dial);
  dial.scale(2,2);
  function bands(values) {
    pen.ground(360,93);
    dial.font='14px Georgia';
    dial.textAlign='center';
    dial.fillStyle='#552d16';
    for(let k=0;k<5;k++) {
      const x=36+k*72;
      pen.circle(x,36,24,{a:k===2?1:.45});
      pen.knot(x,36,1.8);
      if (values) {
        const {i,q}=values[k],r=Math.hypot(i,q);
        const scale=22/Math.max(.35,r);
        if (r>.008) pen.arrow(x,36,x+i*scale,36-q*scale,{w:2});
      }
      dial.fillText((k+8)+' Hz',x,81);
    }
  }
  c.scale(2,2);
  let source=null, frames=[], request=0, cursor=0, last=0;
  const backdrop=document.createElement('canvas');
  backdrop.width=960; backdrop.height=720;
  const g=backdrop.getContext('2d'), sand=Pyro.kit(g);
  g.scale(2,2);
  sand.ground(480,360,13);
  for(let k=0;k<32;k++) {
    const ridge=Array.from({length:51},(_,i)=>[i*10-10,k*14-32+17*Math.sin(i/8+k*.24)+5*Math.cos(i/3-k*.12)]);
    sand.line(ridge,{a:k%4===0?.18:.08,w:1,ends:false,seed:k});
  }
  for (let i=0;i<90;i++) {
    const x=(i*127)%480,y=(i*i*113+27*i)%360;
    sand.knot(x,y,.6+i%3*.25);
  }
  function drawWorm(path) {
    const spine=[path.at(-1)];
    for(let i=path.length-2;i>=0 && spine.length<12;i--) {
      const [x,y]=spine.at(-1), [u,v]=path[i], d=Math.hypot(u-x,v-y);
      if(d>=6) {
        spine.push([x+6*(u-x)/d,y+6*(v-y)/d]);
        i++;
      }
    }
    const [x,y]=spine[0], [u,v]=spine.at(-1);
    const angle=spine.length>1 ? Math.atan2(v-spine.at(-2)[1],u-spine.at(-2)[0]) : 2.45;
    while(spine.length<12) {
      const j=spine.length;
      const [a,b]=spine.at(-1);
      spine.push([a+6*Math.cos(angle+j*.095),b+6*Math.sin(angle+j*.095)]);
    }
    for(let j=11;j>=1;j--) {
      const [a,b]=spine[j],r=9-j*.59;
      ink.smudge(a+1,b+3,r*1.6,r);
      ink.ball(a,b,r,{wash:'#49756955',seed:j,w:1.1,n:18});
    }
    ink.ball(x,y,10,{wash:'#5d9a9688',seed:22});
    const theta=Math.atan2(y-spine[1][1],x-spine[1][0]);
    for (const side of [-1,1]) {
      const t=theta+side*.65;
      ink.knot(x+6*Math.cos(t),y+6*Math.sin(t),1.8);
    }
  }
  function thumper(time) {
    const [x,y]=source.map(n=>240*n);
    const lift=10*Math.sin(Math.PI*time)**2;
    // Slow illustrative ripples. The receiver uses the field in thumper.js.
    for(let j=0;j<4;j++) {
      const p=((time/4+j/4)%1);
      ink.circle(x,y,12+p*158,{w:1.5,a:.45*(1-p),seed:j});
    }
    ink.smudge(x,y,21,11,{tint:'ember'});
    ink.ball(x,y,11,{ry:4,wash:'#c2461277'});
    const side=y<36?1:-1;
    ink.seg(x,y+side*2,x,y+side*(22+lift),{w:3});
    ink.ball(x,y+side*(13+lift),8,{ry:6,wash:'#bf5113bb'});
    ink.seg(x-7,y+side*(23+lift),x+7,y+side*(23+lift),{w:3});
  }
  globalThis.addEventListener?.('davinci-redraw', () => paint());
  function paint() {
    drawEar(frames[Math.floor(cursor)]);
    spectrum();
    c.drawImage(backdrop,0,0,480,360);
    if (!source) {
      bands();
      drawWorm([[240,180]]);
      c.fillStyle='#552d16'; c.font='italic 20px Georgia'; c.textAlign='center';
      c.fillText('Where shall I listen?',240,100);
      c.font='15px Georgia'; c.fillText('Tap to plant a thumper',240,291);
      return;
    }
    const i=Math.floor(cursor), f=frames[i], path=frames.slice(0,i+1).map(point);
    bands(f.bands);
    c.beginPath();
    for (const [x,y] of path) c.lineTo(x,y);
    c.strokeStyle='#5e32177a'; c.lineWidth=1.6; c.stroke();
    for (let j=0;j<=i;j++) if(frames[j].stop) ink.knot(...path[j],2);
    thumper(f.time/4);
    drawWorm(path);
    const shift=i<10?0:f.cycles-frames[i-10].cycles;
    $('estimate').textContent='Clock estimate · '+(Thumper.carrier+f.drift).toFixed(3)+' Hz'+(f.stop?' · listening':'');
    $('beat').textContent=f.calibrating?'Tuning…':(Math.abs(shift)<.005?'Still':shift>0?'Rising':'Falling')+' · '+shift.toFixed(2)+' Hz';
    $('signal').firstElementChild.style.left=(50+Math.max(-48,Math.min(48,shift*65)))+'%';
    seek.value=i;
    const end=i===frames.length-1;
    const gap=Math.hypot(f.pos[0]-source[0],f.pos[1]-source[1]);
    result.textContent=end ? 'Finished '+Math.round(gap*100)+' cm away · '+f.time.toFixed(1)+' s simulated' :
      f.time.toFixed(1)+' s · '+(f.calibrating?'Matching the thumper':$('sense').value==='phase'?
      'Phase gain '+f.cycles.toFixed(2)+' cycles':'Amplitude '+f.amplitude.toFixed(3));
  }
  function pause() {
    cancelAnimationFrame(request);
    request=0;
    pauseButton.textContent='Play';
  }
  function animate(now) {
    cursor=Math.min(frames.length-1,cursor+Math.max(0,Math.min(100,now-last))*Number($('rate').value)/100);
    last=now;
    paint();
    if(cursor>=frames.length-1) pause();
    else request=requestAnimationFrame(animate);
  }
  function play() {
    if(cursor>=frames.length-1) cursor=0;
    last=performance.now();
    pauseButton.textContent='Pause';
    request=requestAnimationFrame(animate);
  }
  function run() {
    pause();
    if(!source) { result.textContent='Tap the sand to plant a thumper.'; return; }
    const switching=$('pitch').value==='switch';
    const sound=Thumper.wave(source,$('surface').value,{delay:$('delay').checked,
      offset:switching?-.05:+$('pitch').value,changeAt:switching?17:Infinity});
    frames=Thumper.hunt(sound,$('sense').value,$('tune').value,13,true,$('shape').value).frames;
    seek.max=frames.length-1;
    for(const id of ['seek','pause','replay','clear']) $(id).disabled=false;
    cursor=matchMedia('(prefers-reduced-motion: reduce)').matches ? frames.length-1 : 0;
    paint();
    if(!cursor) play();
  }
  function place(x,y) {
    source=[Math.max(.06,Math.min(1.94,x)),Math.max(.06,Math.min(1.44,y))];
    run();
  }
  board.onclick=e=>{
    const rect=board.getBoundingClientRect();
    place(2*(e.clientX-rect.left)/rect.width,1.5*(e.clientY-rect.top)/rect.height);
  };
  board.onkeydown=e=>{
    const delta={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[e.key];
    if(!delta) return;
    e.preventDefault();
    const [x,y]=source??[1,.75];
    place(x+delta[0],y+delta[1]);
  };
  $('clear').onclick=()=>{
    pause();
    frames=[]; source=null; cursor=seek.value=0;
    for(const id of ['seek','pause','replay','clear']) $(id).disabled=true;
    $('beat').textContent='Listening';
    $('estimate').textContent='Clock estimate · waiting';
    $('signal').firstElementChild.style.left='50%';
    run(); paint();
  };
  for(const id of ['sense','surface','delay','pitch','tune']) $(id).onchange=run;
  seek.oninput=()=>{ pause(); cursor=+seek.value; paint(); };
  pauseButton.onclick=()=>request?pause():play();
  $('replay').onclick=run;
  $('shape').onchange=()=>{
    ear=Helix.steering($('shape').value);
    $('shape-note').textContent=notes[$('shape').value];
    if (source) run(); else paint();
  };
  $('shape-note').textContent=notes.wound;
  paint();
  return {run,pause};
}
