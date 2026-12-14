(() => {
  'use strict';
  const M=BoltRooms, $=id=>document.getElementById(id);
  const scene=$('scene'), g=scene.getContext('2d'), P=Pyro.kit(g);
  g.scale(2,2);
  const presets=['Morning window','Under the awning','Frozen floor','Narrow passage','Afterglow'].map((name,i)=>{
    const w=M.room();
    if(i===1){w.lamp=6; w.tiles.fill('shade',14,17)}
    if(i===2){w.lamp=-9; w.tiles.fill('ice',10,20)}
    if(i===3){w.tiles[8]=w.tiles[15]='stop'}
    if(i===4)w.delay=true;
    return {name,w};
  });
  const storage='creepy.frankenbolt.rooms.v1';
  let data,local=true;
  try {data=JSON.parse(localStorage.getItem(storage))} catch {local=false}
  data??={s:M.birth(),w:M.room(),rooms:[],selected:0,auto:true};
  const {s}=data;
  let w=data.w, running=true, cursor=null, brush='Lamp', hover=null, dragging=false;
  let undo=[], lastTile, fromX=s.plant[0]*100, began=0, motion;
  const fmt=v=>Number.isFinite(v)?(v>0?'+':'')+v.toFixed(1):'—';
  const X=x=>400+28*x;
  const status=msg=>$('saveMsg').textContent=msg;
  function persist(){
    try {if(local)localStorage.setItem(storage,JSON.stringify(data))}
    catch {local=false}
    $('saved').textContent=local?'Saved in this browser · '+s.id:'Session only · storage unavailable';
  }
  function options(){
    $('rooms').replaceChildren(...presets.concat(data.rooms).map(({name},i)=>new Option(name,i)));
    const draft=new Option('Edited room','-1');draft.disabled=true;$('rooms').add(draft);
    $('rooms').value=data.selected;
  }
  function sync(){
    $('rooms').value=data.selected;
    $('power').value=w.power;
    for(const k of ['delay','passive','missing'])$(k).checked=w[k];
    $('auto').checked=data.auto;
  }
  function saveUndo(){
    undo.push({w:M.copy(w),selected:data.selected});
    if(undo.length>40)undo.shift();
  }
  function edited(){
    data.selected=-1;
    $('rooms').value='-1';
    status('');
    persist();
    update();
  }
  function load(item){
    data.w=w=M.copy(item.w);
    data.selected=item.selected;
    sync();
    persist();
    update();
  }
  $('rooms').onchange=()=>{
    const i=+$('rooms').value;
    if(i<0){sync();return}
    saveUndo();
    const item=presets.concat(data.rooms)[i];
    load({w:item.w,selected:i});
    status('Loaded '+item.name);
  };
  $('name').onkeydown=e=>{if(e.key==='Enter')$('save').click()};
  $('save').onclick=()=>{
    const name=$('name').value.trim();
    if(!name)return status('Give this room a name first.');
    if(presets.concat(data.rooms).some(item=>item.name.toLowerCase()===name.toLowerCase()))
      return status('That name is taken. Choose a new name.');
    data.rooms.push({name,w:M.copy(w)});
    data.selected=presets.length+data.rooms.length-1;
    options(); persist(); $('name').value='';
    status('Added '+name+' to the room list.');
  };
  $('undo').onclick=()=>{if(undo.length){load(undo.pop());status('Last room edit undone.')}};
  $('flip').onclick=()=>{saveUndo();w.lamp*=-1;w.tiles.reverse();edited()};
  $('clear').onclick=()=>{saveUndo();w.tiles.fill('plain');edited()};
  let adjusting=false;
  $('power').oninput=()=>{
    if(!adjusting)saveUndo();
    adjusting=true;w.power=+$('power').value;edited();
  };
  $('power').onchange=()=>{adjusting=false};
  for(const k of ['delay','missing','passive'])$(k).onchange=()=>{saveUndo();w[k]=$(k).checked;edited()};
  const hints={
    Lamp:'Drag across the room to move the lamp. Try taking it past the ball.',
    Shade:'Paint a canopy. It takes 120 lux off the reading underneath.',
    Ice:'Paint a slippery patch under the ball. Watch how far it rolls.',
    Stop:'Place a peg to block entry to a tile. The motor still tries.',
    Erase:'Brush over the floor to remove shade, ice or pegs.'
  };
  function choose(name){
    brush=name;
    for(const b of $('tools').children)b.setAttribute('aria-pressed',String(b.textContent===name));
    $('tip').textContent=hints[name];
  }
  for(const name in hints){
    const b=document.createElement('button');
    b.className='cc-btn';b.textContent=name;b.onclick=()=>choose(name);$('tools').append(b);
  }
  function col(e){
    const bounds=scene.getBoundingClientRect();
    return M.tile(((e.clientX-bounds.left)*800/bounds.width-400)/28);
  }
  function paint(i){
    if(brush==='Lamp')w.lamp=i-12;
    else for(let j=Math.min(lastTile??i,i);j<=Math.max(lastTile??i,i);j++)
      w.tiles[j]=brush==='Erase'?'plain':brush.toLowerCase();
    lastTile=i;
    edited();
  }
  scene.onpointerdown=e=>{
    if(cursor!==null||!e.isPrimary||e.button!==0)return;
    scene.setPointerCapture(e.pointerId);
    dragging=true;lastTile=null;saveUndo();hover=col(e);paint(hover);
  };
  scene.onpointermove=e=>{
    if(!e.isPrimary)return;
    hover=col(e);
    if(dragging&&hover!==lastTile)paint(hover);
    else draw();
  };
  scene.onlostpointercapture=()=>{dragging=false;lastTile=null;hover=null;draw()};
  scene.onpointerleave=()=>{if(!dragging){hover=null;draw()}};
  scene.onkeydown=e=>{
    if(cursor!==null||!['ArrowLeft','ArrowRight',' ','Enter'].includes(e.key))return;
    e.preventDefault();
    hover??=12;
    if(e.key.startsWith('Arrow'))hover=Math.max(0,Math.min(24,hover+(e.key==='ArrowRight'?1:-1)));
    else {saveUndo();lastTile=null;paint(hover);lastTile=null}
    draw();
  };
  function trial(){
    M.propose(s,s.kind==='signed'?'lag':'signed');
  }
  function retire(){
    M.note(s,'Retired '+M.names[s.shadow.kind]+' after '+s.shadow.n+' moves.');
    s.shadow=null;
  }
  function advance(){
    fromX=s.plant[0]*100;
    const r=M.tick(s,w);
    r.room=M.copy(w);
    if(data.auto){
      if(M.eligible(s.shadow))M.change(s);
      else if(s.shadow?.n>=24)retire();
      else if(!s.shadow&&s.age%16===0&&M.rows(s).length>=8){
        // A scheduled teaching opportunity, independent of room settings.
        const recent=s.history.slice(-12).filter(r=>r.error!=null);
        if(s.kind==='pooled'||recent.some(r=>Math.abs(r.error)>8))trial();
      }
    }
    began=running?performance.now():0;
    persist(); update();
    cancelAnimationFrame(motion);
    if(running)motion=requestAnimationFrame(animate);
  }
  function animate(now){
    draw();
    if(now-began<390&&running)motion=requestAnimationFrame(animate);
  }
  $('run').onclick=()=>{running=!running;update()};
  $('step').onclick=()=>{running=false;advance()};
  $('auto').onchange=()=>{data.auto=$('auto').checked;persist();update()};
  for(const [id,act] of Object.entries({test:trial,adopt:()=>M.change(s),discard:retire,restore:()=>M.change(s,true)})){
    $(id).onclick=()=>{data.auto=false;act();sync();persist();update()};
  }
  $('scrub').oninput=()=>{running=false;cursor=+$('scrub').value;update()};
  $('latest').onclick=()=>{cursor=null;update()};
  $('lab').ontoggle=()=>{if(!$('lab').open&&cursor!==null)$('latest').click()};
  const current=()=>cursor===null?s.history.at(-1):s.history[cursor];
  function update(){
    const r=current(), t=s.shadow, replay=cursor!==null;
    $('clock').textContent='Step '+(r?.age||0)+'  ·  Generation '+(replay?r.gen:s.gen);
    $('light').textContent=r?.light==null?'—':r.light.toFixed(1);
    $('forecast').textContent=fmt(r?.forecast);
    $('actual').textContent=fmt(r?.delta);
    $('error').textContent=fmt(r?.error);
    $('watts').textContent=w.power+' lx';
    $('run').textContent=running?'Pause':'Wake';
    $('mode').textContent=replay?'Recorded step':(running?'Live':'Paused')+' · '+M.names[s.kind];
    $('activity').textContent=!r?'Waiting for the first movement.':(r.accepted?(r.accepted>0?'Right':'Left')+(r.stopped?' · stopped at the edge':''):'Drive refused')+
      ' · '+r.x.toFixed(2)+' cm · '+(r.light==null?'No light reading':r.delta==null?'Waiting for a pair':'Error is the change in light minus the forecast.');
    $('idea').textContent=t?'Trying '+M.names[t.kind]+' alongside the current forecast. '+t.n+' fresh moves.':
      s.events[0]?.text||'One average blends both directions. Watch for a new forecast after 16 moves.';
    $('memory').textContent=(s.kind==='pooled'?[['All moves','all']]:[['Left',-1],['Still',0],['Right',1]])
      .map(([name,k])=>name+' · '+fmt(s.mem[k][1])+' lx over '+s.mem[k][0]+' pairs').join('\n');
    $('score').textContent=t?'Mean error in lux, current → candidate. Earlier '+t.replay.map(v=>v.toFixed(2)).join(' → ')+
      '. Fresh '+(t.n?t.loss.map(v=>(v/t.n).toFixed(2)).join(' → '):'pending')+'.':'Start a trial after eight moving pairs. Manual choices turn automatic trials off.';
    $('test').textContent=s.kind==='signed'?'Try previous direction':'Try direction';
    $('test').disabled=!!t||M.rows(s).length<8||replay;
    $('adopt').disabled=!M.eligible(t)||replay;
    $('discard').disabled=!t||replay;
    $('restore').disabled=!s.previous||!!t||replay;
    $('undo').disabled=!undo.length||replay;
    for(const id of ['rooms','power','flip','clear','save','run','step','auto','delay','missing','passive'])$(id).disabled=replay;
    $('scrub').max=Math.max(0,s.history.length-1);
    $('scrub').disabled=!r;
    $('scrub').value=cursor??$('scrub').max;
    $('latest').disabled=!replay;
    $('frame').textContent=replay?'Step '+r.age+' · memory shows present':'Present';
    $('log').replaceChildren(...s.events.map(e=>{
      const li=document.createElement('li');li.textContent=e.age+' · '+e.text;return li;
    }));
    draw();
  }
  function draw(){
    const r=current(), world=cursor===null?w:r.room, lamp=X(world.lamp);
    const mix=running&&began?Math.min(1,(performance.now()-began)/390):1;
    const x=X(fromX+((r?.x??0)-fromX)*(.5-.5*Math.cos(Math.PI*mix)));
    const shape=(pts,color,a)=>{
      P.wash(c=>{for(const [x,y] of pts)c.lineTo(x,y);c.closePath()},color,a);
      P.nervous(pts,{close:true});
    };
    P.ground(800,460,17);
    // Lamp on a sliding rail, with a soft cone that follows it.
    P.tube([[38,24],[762,24]],3);
    P.tube([[lamp,23],[lamp,61]],3);
    P.ball(lamp,24,7);
    P.smudge(lamp,116,260,175,{tint:'ochre',a:world.power/1100});
    P.wash(c=>{c.moveTo(lamp-32,81);c.lineTo(lamp+32,81);c.lineTo(lamp+210,261);c.lineTo(lamp-210,261)},'ochre',world.power/3000);
    P.ball(lamp,84,15,{wash:Pyro.tint('ochre',world.power/680)});
    const hood=[[lamp-12,54],[lamp+12,54],[lamp+43,84],[lamp-43,84]];
    shape(hood,'rust',.42);P.hatchPoly(hood,{gap:3,cross:.42});
    if(world.power)for(let k=-2;k<=2;k++)P.seg(lamp+k*13,106-k*k*2,lamp+k*20,129-k*k*3,{a:.6});
    const labelX=lamp>400?53:747;
    P.label(cursor==null?(brush==='Lamp'?'Move the lamp':brush+' · paint the floor'):'Recorded room',labelX,64,{size:21,align:lamp>400?'left':'right'});
    P.label(cursor==null&&brush==='Lamp'?'↔':'',labelX,93,{size:30,align:lamp>400?'left':'right'});
    // Bench, stops and painted strips.
    const plank=[[39,254],[761,254],[761,304],[39,304]];
    shape(plank,'clay',.16);
    P.hatchPoly([[39,291],[761,291],[761,304],[39,304]],{gap:4});
    for(let i=0;i<25;i++){
      const left=X(i-12)-14, material=world.tiles[i];
      g.fillStyle=Pyro.tint('ochre',M.lighting(world,i-12)/750);
      g.fillRect(left,257,28,33);
      P.seg(left,258,left,290,{a:.35});
      if(material==='shade'){
        g.fillStyle=Pyro.tint('plum',.16);
        g.fillRect(left,146,28,145);
        const hood=[[left,134],[left+28,134],[left+31,151],[left-3,151]];
        shape(hood,'plum',.45);P.hatchPoly(hood,{gap:4});
        P.seg(left,135,left,257,{a:.4});
      }else if(material==='ice'){
        g.fillStyle=Pyro.tint('sea',.48);
        g.fillRect(left,245,28,44);
        P.nervous([[left,246],[left+28,246]]);
        for(let k=0;k<3;k++)P.seg(left+k*7,275,left+11+k*7,260,{a:.55});
      }else if(material==='stop'){
        P.tube([[left+14,267],[left+14,202]],6);
        P.ball(left+14,199,11,{wash:Pyro.tint('rust',.6)});
        P.scribble(left+14,270,11,{flat:.2});
      }
    }
    P.seg(750,258,750,290);
    for(let i=-12;i<=12;i+=4)P.label(i+'',X(i),329,{align:'center',size:17});
    P.label('cm',770,329,{size:15});
    if(hover!=null&&cursor===null){
      const h=X(hover-12);
      g.fillStyle=Pyro.tint('moss',.18);g.fillRect(h-14,109,28,183);
      P.nervous([[h-14,108],[h+14,108],[h+14,291],[h-14,291]],{close:true});
    }
    P.scribble(x,250,51,{flat:.09,n:75,a:.32});
    P.ball(x,203,48,{n:860,w:2,seed:42,wash:Pyro.tint('ash',.11)});
    P.circle(x,203,47,{ry:14,rot:-.22,a:.58});
    P.circle(x,203,47,{ry:21,rot:1.13,a:.4});
    P.knot(x+43*Math.sin(x/47),203+43*Math.cos(x/47),3);
    for(let j=0;j<8;j++)for(let i=0;i<8;i++){
      const on=r?.light!=null&&j*8+i<Math.round(r.light/10);
      P.knot(x-19.25+i*5.5,222-j*5.5,on?2.16:1.1,on?.88:.26);
    }
    if(r?.accepted)P.arrow(x+r.accepted*52,205,x+r.accepted*78,205,{w:2});
    const history=s.history.slice(0,(cursor??s.history.length-1)+1).slice(-44);
    P.grid(142,352,611,84,28);
    function trace(field,mid,label,scale,color){
      P.label(label,32,mid+6,{size:20,bold:true});
      let last;
      history.forEach((v,i)=>{
        if(v[field]==null){last=null;return}
        const pt=[751-(history.length-i-1)*14,mid-Math.max(-19,Math.min(19,(v[field]-(field==='light'?320:0))*scale))];
        if(last)P.line([last,pt],{col:Pyro.tint(color,.95),w:2.4});
        P.knot(...pt,i===history.length-1?3.5:1.35);
        last=pt;
      });
    }
    trace('light',373,'Light',.061,'sea');
    trace('error',415,'Error',19/Math.max(28,...history.map(v=>Math.abs(v.error||0))),'ember');
  }
  options();sync();choose('Lamp');persist();update();
  setInterval(()=>{if(running&&!document.hidden)advance()},550);
})();
