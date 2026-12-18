import {tank} from './feeding.js';
import {begin} from './lesson.js';
import {sensitivity} from './curiosity.js';
import {effective} from './reward.js';
import load from '../tentacle/mujoco.js';
import {rates} from './forecast.js';
import {Sea,angles} from './free.js';
const el=id=>document.getElementById(id);
const cv=el('stage'), P=Pyro.kit(cv.getContext('2d')), scale=149;
const hints={
  pull:'Drag any joint. Hold it while the rest of the body moves.',
  food:'Tap beside a sucker to drop a morsel into the water.',
  shadow:'Press and sweep across the water. Release to lift the shadow.'
};
async function play(){
  const json=path=>fetch(path).then(r=>r.json());
  const [mj,tent,birth]=await Promise.all([load(),json('../tentacle/tent.json'),json('birth.json')]);
  const [genes,glands,reward,satisfaction,curiosity]=await Promise.all([json('plasticity.json'),json('glands.json'),json('reward.json'),json('satisfaction.json'),json('curiosity.json')]);
  const mantle=await json('active.json'), material=await json('material.json');
  const rhythm=await json('rhythm.json');
  const config=await json('routes.json');
  const selector=el('brain');
  const requested=new URLSearchParams(location.search).get('brain');
  selector.value=['original','forecast','glands','reward','satisfaction','curious','active','material','rhythm','routes'].includes(requested)?requested:'active';
  const sea=new Sea(mj,tent.xml[8],birth.nodes);
  const drive=el('drive');
  const requestedDrive=new URLSearchParams(location.search).get('drive');
  drive.value=['jet','off'].includes(requestedDrive)?requestedDrive:'arms';
  let origin,contactTime=0,lesson=null,pulse=0;
  const sense=sea.sense.bind(sea);
  let garden=null;
  function offer(i,delta,r){
    const [x,z]=sea.center,a=sea.d.qpos[2]+angles[i]+delta;
    sea.place(0,[x+r*Math.cos(a),z+r*Math.sin(a)]);
    sea.mj.mj_forward(sea.m,sea.d);
    contactTime=0;
  }
  el('north').onclick=()=>offer(5,-.17,1.46);
  el('south').onclick=()=>offer(2,.16,1.53);
  const recent=[];
  function rebirth(){
    garden=null;
    sea.sense=()=>lesson?{...sense(),pulse}:sense();
    const feeding=el('series').value==='feed'&&selector.value==='routes';
    el('feeding').hidden=!feeding;
    el('diet').textContent='';
    el('energy').disabled=feeding;
    el('flipSchool').parentElement.hidden=feeding;
    el('flipOutlet').parentElement.hidden=feeding;
    el('pulseLine').hidden=feeding;
    const triple=el('series').value==='three';
    const tide=el('series').value==='tide';
    el('tide').hidden=!tide;
    el('secretion').textContent='';
    const adaptive=el('series').value==='spectrum';
    el('spectrum').hidden=!adaptive;
    el('dominant').textContent='';
    const routes=tide||adaptive||feeding?{...config.routes,orders:[2,3],rate:.25,spectrum:true,untapered:true,...(tide?{retention:{short:.92,learning:1,slope:40}}:{})}:triple&&el('beat').checked?{...config.routes,orders:[1,2],beat:true}:config.routes;
    if(feeding)routes.retention={short:.92,learning:1,slope:40,taste:{rate:.15,turnover:.25,grip:5}};
    sea.plasticity=({original:null,forecast:genes,glands:{...genes,glands},
      reward:{...genes,glands,reward},satisfaction:{...genes,glands,reward,satisfaction},
      routes:{...genes,glands,reward,satisfaction,curiosity,mantle,material,rhythm,routes},
      rhythm:{...genes,glands,reward,satisfaction,curiosity,mantle,material,rhythm},
      material:{...genes,glands,reward,satisfaction,curiosity,mantle,material},
      active:{...genes,glands,reward,satisfaction,curiosity,mantle},
      curious:{...genes,glands,reward,satisfaction,curiosity}})[selector.value];
    el('interest').hidden=!sea.plasticity?.curiosity;
    el('noInterest').checked=false;
    el('adaptation').hidden=!sea.plasticity?.satisfaction;
    el('bypass').checked=false;
    el('regulation').hidden=!sea.plasticity?.glands;
    el('swimOrgan').hidden=!sea.plasticity?.reward;
    el('blockReward').checked=false;
    el('clamp').checked=false;
    el('school').hidden=!sea.plasticity;
    el('freeze').checked=false;el('mute').checked=false;
    const active=selector.value==='active';
    el('reach').hidden=!active;
    el('blind').checked=false;
    const learner=selector.value==='rhythm';
    const soft=selector.value==='material'||learner;
    el('rhythmPanel').hidden=!learner;
    el('materialPanel').hidden=!soft;
    const routed=selector.value==='routes';
    el('routePanel').hidden=!routed;
    drive.disabled=active||soft||routed;
    if(routed)drive.value='arms';
    if(soft)drive.value='arms';
    if(active)drive.value='arms';
    sea.drive=drive.value;
    sea.foodCount=active?1:8;
    sea.reset();
    el('blocks').hidden=!triple;
    el('singleTiming').style.display=triple||adaptive||tide||feeding?'none':'';
    lesson=routed?begin(sea,config,feeding?{spacing:1}:tide?{spacing:1,odd:'last',
      tide:{count:Number(el('lifeStage').value),fuel:el('fuelTest').checked,delay:el('delayTide').checked?15:14,convention:el('reverseTide').checked?-1:1,mute:el('muteTide').checked},
      world:el('flipSchool').checked?-1:1,swap:el('flipOutlet').checked}:{odd:el('odd').value,keep:el('keepTrace').checked,spacing:adaptive?Number(el('spacing').value):0,equal:el('equalMix').checked,jitter:Number(el('mistime').value),blocks:triple?[0,1,2].map(j=>Number(el('clue'+j).value)):null,world:el('flipSchool').checked?-1:1,second:Number(el('timing').value),swap:el('flipOutlet').checked}):null;
    if(feeding)sea.brain.cut.immature=true;
    if(routed)el('routeFirst').textContent='Waiting for first contact';
    if(learner)sea.brain.cut.noCredit=el('noCredit').checked;
    if(soft){
      sea.brain.cut.elasticOnly=el('substance').value==='elastic';
      sea.brain.cut.rigid=el('substance').value==='rigid';
    }
    if(active){
      for(let i=1;i<8;i++)sea.place(i,[20+i,20]);
      offer(1,.14,1.34);
    }
    origin=sea.massCenter;trail=[];cursor=0;pointer=null;recent.length=0;
    el('accuracy').textContent='Waiting for the first two samples.';
  }
  function advance(){
    if(!sea.plasticity){sea.step();return;}
    sea.brain.cut.rates=el('clamp').checked?Array(8).fill(genes.rate):null;
    sea.brain.cut.blind=el('blind').checked;
    sea.brain.cut.noInterest=el('noInterest').checked;
    sea.brain.cut.bypass=el('bypass').checked;
    sea.brain.cut.blockReward=el('blockReward').checked;
    sea.brain.cut.freeze=el('freeze').checked;
    sea.brain.cut.mute=el('mute').checked;
    if(lesson&&sea.plasticity.routes?.retention?.taste&&sea.t>=lesson.maturation){
      if(!garden){
        Object.assign(sea.brain.cut,{immature:false,lock:true,noGlandLearning:el('stopTaste').checked});
        sea.sense=sense;
        garden=tank(sea,{period:Number(el('season').value)});
      }
      garden.step();
      const {timeline,meals}=garden.result(),r=timeline.at(-1);
      el('routeStage').textContent=garden.done()?(sea.energy<=0?'Energy exhausted':'24 offers completed'):'Offer '+(r.k+1)+' of 24';
      el('routeFirst').textContent=timeline.map(x=>({'+':'●',x:'×','=':'=', '-':'·'})[x.result]).join(' ');
      el('diet').textContent=meals+(meals===1?' meal · ':' meals · ')+Math.round(sea.energy*100)+'% energy · ● food / × bitter / · no grip yet';
      return;
    }
    const prior=sea.brain.lobes.map(l=>l.learn.slice(8,16).map(p=>[p.forecast,p.last,p.last+p.delta]));
    pulse=lesson?lesson.before():0;
    sea.step();
    if(lesson){
      const first=lesson.after();
      const elapsed=sea.t-1-lesson.start;
      el('routeStage').textContent=elapsed<0?(lesson.spacing?'Learning twelve pulse pairs':'Learning four pulse pairs'):sea.t<=lesson.release?('Listening to '+lesson.train.length+' pulses'):'Two morsels offered';
      if(lesson.tide&&sea.t>lesson.maturation){
        if(elapsed<0)el('routeStage').textContent='Learning how long to remember · '+Math.min(lesson.tide.count,Math.ceil((sea.t-lesson.maturation)/131))+' / '+lesson.tide.count;
        if(sea.t<=lesson.release){
          const level=sea.brain.lobes[0].retention.level;
          el('secretion').textContent='Signal left after 40 ticks · '+(100*level**40).toFixed(1)+'%';
        }
      }
      if(lesson.spacing&&elapsed<=0){
        const w=sea.brain.lobes[1].channel.weights;
        const modes=[1,2,3,4,6,8,9,11,12,13,16,17];
        const strength=modes.map((_,j)=>Math.hypot(w[2*j],w[2*j+1]));
        if(Math.max(...strength)>0)el('dominant').textContent='Strongest learned beat in the lower lobe · '+modes[strength.indexOf(Math.max(...strength))]+' / 35 ticks';
      }
      if(lesson.spacing&&sea.t===lesson.release+1){
        const pct=k=>Math.round(100*sea.brain.lobes[sea.brain.cut.reverseValve?7-k:k].channel.flow);
        el('dominant').textContent+=' · At release, upper '+pct(6)+'%, lower '+pct(1)+'%';
      }
      el('routeFirst').textContent=first?first+' touched first':'Waiting for first contact';
      const ctx=el('pulseLine').getContext('2d');
      ctx.clearRect(0,0,600,130);
      lesson.train.forEach((v,j)=>{
        ctx.fillStyle=elapsed<v?'#cbbca5':j===1?'#ba5821':'#23616a';
        ctx.fillRect(8+v*568/lesson.train.at(-1),5,12,31);
      });
      ctx.font='23px sans-serif';
      for(const [i,k] of [6,1].entries()){
        ctx.fillStyle='#774525';ctx.fillText(i?'Lower':'Upper',5,74+42*i);
        ctx.fillStyle='#266679';
        ctx.fillRect(96,55+42*i,490*sea.brain.lobes[sea.brain.cut.reverseValve?7-k:k].channel.flow,21);
      }
    }
    if(selector.value==='active'){
      const ids=sea.last.touch.flatMap((row,i)=>row.some(Boolean)?[i+1]:[]);
      contactTime=ids.length?contactTime+1:0;
      el('catch').textContent=!ids.length?'No contact':
        (ids.length===1?'Arm ':'Arms ')+ids.join(' + ')+' in contact / '+(.02*contactTime).toFixed(2)+' s';
    }
    if(sea.t<2)return;
    const squared=[0,0,0];
    prior.forEach((row,i)=>row.forEach((values,j)=>values.forEach((v,k)=>{
      squared[k]+=(v-sea.last.angle[i][j])**2;
    })));
    recent.push(squared);
    if(recent.length>50)recent.shift();
    if(sea.t%5===0){
      el('accuracy').textContent='Angle error in degrees (RMS) '+['Learned','Hold','Straight ahead'].map((name,k)=>{
        const error=Math.sqrt(recent.reduce((s,r)=>s+r[k],0)/(recent.length*64));
        return name+' '+(error*180/Math.PI).toFixed(3);
      }).join(' / ');
    }
  }
  let mode='pull', paused=false, slow=false, cursor=0, trail=[], pointer=null;
  el('hint').textContent=hints.pull;
  for(const btn of el('tools').children) btn.onclick=()=>{
    mode=btn.dataset.tool;
    for(const b of el('tools').children)b.classList.toggle('on',b===btn);
    el('hint').textContent=hints[mode];
  };
  el('pause').onclick=e=>{paused=!paused;e.target.textContent=paused?'Run':'Pause';};
  el('slow').onclick=e=>{slow=!slow;e.target.classList.toggle('on',slow);};
  for(const key of ['season','stopTaste','lifeStage','fuelTest','delayTide','reverseTide','muteTide','odd','keepTrace','spacing','equalMix','beat','mistime','series','clue0','clue1','clue2'])el(key).onchange=rebirth;
  el('timing').onchange=el('flipSchool').onchange=el('flipOutlet').onchange=el('noCredit').onchange=el('substance').onchange=el('reset').onclick=selector.onchange=drive.onchange=rebirth;
  rebirth();
  for(const key of ['hunger','energy','curiosity']) el(key).oninput=e=>{
    const v=e.target.value/100;
    if(key==='hunger')sea.gut=1-v;else sea[key]=v;
  };
  const screen=([x,z])=>[450+scale*(x-sea.center[0]),370-scale*(z-sea.center[1])];
  function move(e){
    const r=cv.getBoundingClientRect();
    pointer=[((e.clientX-r.left)*900/r.width-450)/scale,(370-(e.clientY-r.top)*740/r.height)/scale];
    follow();
  }
  function follow(){
    if(!pointer)return;
    const pos=pointer.map((x,k)=>x+sea.center[k]);
    if(sea.hand)sea.hand.p=pos;
    if(mode==='shadow')sea.shadow=pos;
    return pos;
  }
  cv.onpointerdown=e=>{
    cv.setPointerCapture(e.pointerId);
    move(e);
    const p=follow();
    if(mode==='food'&&sea.foodCount){
      sea.place(cursor++%sea.foodCount,p);
      sea.mj.mj_forward(sea.m,sea.d);
      contactTime=0;
    }
    if(mode!=='pull')return;
    let best=.32;
    sea.arms.forEach((arm,i)=>arm.forEach(([x,z],k)=>{
      const d=Math.hypot(x-p[0],z-p[1]);
      if(d<best){best=d;sea.hand={i,k:Math.min(7,k),p,load:0};}
    }));
  };
  cv.onpointermove=e=>{if(cv.hasPointerCapture(e.pointerId))move(e);};
  cv.onlostpointercapture=()=>{pointer=null;sea.hand=null;sea.shadow=null;};
  const chart=Pyro.kit(el('fluids').getContext('2d'));
  const curiosityPen=Pyro.kit(el('curves').getContext('2d'));
  function drawGlands(){
    const lobes=sea.brain.lobes;
    if(sea.plasticity.curiosity){
      const p=curiosityPen,levels=lobes.map(l=>l.interest.level);
      p.ground(600,196);
      levels.forEach((v,i)=>{
        const x=55+i*70;
        p.seg(x,141,x,38,{w:13,a:.13});
        if(v>0)p.seg(x,141,x,141-103*v,{w:13,a:.85});
        p.label(v.toFixed(2),x,26,{size:21,align:'center'});
        p.label(String(i+1),x,176,{size:24,align:'center',bold:true});
      });
      const peak=Math.max(...levels);
      const next=sensitivity(sea.curiosity,el('noInterest').checked?0:peak,curiosity);
      el('focus').textContent='Peak sensitivity '+next.toFixed(3)+' / base '+sea.curiosity.toFixed(3);
    }
    if(sea.brain.reward){
      const o=sea.brain.reward;
      el('rewardLevel').value=o.level;
      if(sea.plasticity.satisfaction){
        const dose=el('freeze').checked||el('blockReward').checked?0:
          effective(o,satisfaction,el('bypass').checked);
        el('slowLevel').value=o.satisfaction;
        el('doseLevel').value=dose;
        el('doseReadout').textContent='Satisfaction '+o.satisfaction.toFixed(3)+' / next dose '+dose.toFixed(3);
      }
      const status=sea.drive==='jet'?'Jet on':sea.hand?'Held':el('freeze').checked?'Learning frozen':
        el('blockReward').checked?'Receptors blocked':o.points.length<=2*reward.half?'Sampling':'Receptors open';
      const max=Math.max(...lobes.flatMap(l=>l.contacts.flat().map(c=>Math.abs(c.change))));
      el('rewardReadout').textContent=status+' / level '+o.level.toFixed(3)+' / largest weight change '+max.toFixed(4);
    }
    const gain=rates(lobes,sea.plasticity).map(v=>el('freeze').checked?0:el('clamp').checked?1:v/genes.rate);
    chart.ground(600,232);
    const y=v=>172-42*v;
    chart.seg(45,y(1),573,y(1),{a:.55,w:2});
    chart.label('1x',10,y(1)+6,{size:20});
    gain.forEach((v,i)=>{
      const x=80+65*i;
      if(v>0)chart.seg(x,172,x,y(Math.min(v,3)),{w:14,a:.8});
      chart.label(v.toFixed(2),x,y(Math.min(v,3))-12,{size:20,align:'center'});
      chart.label(String(i+1),x,209,{size:24,align:'center',bold:true});
    });
    const level=k=>(lobes.reduce((s,l)=>s+l.fluid[k],0)/8).toFixed(3);
    el('chemistry').textContent='Mean levels    Fast '+level('fast')+' / Slow '+level('slow');
  }
  function draw(){
    if(sea.plasticity?.glands)drawGlands();
    const [x,z]=sea.center, a=sea.d.qpos[2], arms=sea.arms;
    const local=(u,v)=>screen([x+u*Math.cos(a)-v*Math.sin(a),z+u*Math.sin(a)+v*Math.cos(a)]);
    P.ground(900,740);
    for(let i=-4;i<=4;i++)for(let j=-3;j<=3;j++){
      const [u,v]=screen([Math.floor(x)+i,Math.floor(z)+j]);
      P.thread([u-12,v],[u+12,v],{a:.19,sag:3,seed:i+7*j});
    }
    if(trail.length>1)P.trail(trail.map(screen),{a:.32,w:2});
    if(sea.shadow)P.smudge(...screen(sea.shadow),94,68,{a:.6});
    const jet=sea.cmd?.jet||0;
    if(jet)P.smudge(...local(-.94,0),14+jet*54,12+jet*20,{rot:-a,a:.5*jet*sea.power,tint:'sea'});
    P.ball(...local(-.32,0),80,{ry:48,rot:-a,wash:Pyro.tint('plum',.32),seed:5});
    P.ball(450,370,36,{ry:36,wash:Pyro.tint('ochre',.26),seed:4});
    arms.forEach((arm,i)=>{
      const q=arm.map(screen);
      P.tube(q,q.map((_,k)=>8.5-.7*k),{seed:21+i,wash:Pyro.tint(sea.hand?.i===i?'ember':'ochre',.2)});
      for(let k=0;k<8;k++){
        const [u,v]=q[k].map((x,j)=>(x+q[k+1][j])/2);
        P.circle(u,v,2.8,{w:.75,a:.65,seed:9*k+i});
        P.knot(u,v,2.4,sea.d.ctrl[16*i+8+k]);
      }
    });
    for(const side of [-1,1]) {
      const eye=local(-.17,.21*side);
      P.ball(...eye,9,{seed:12});P.knot(eye[0]+2*Math.cos(a),eye[1]-2*Math.sin(a),5);
    }
    P.circle(450,370,10,{w:2});P.knot(450,370,6);
    sea.food.forEach((p,i)=>P.ball(...screen(p),8,{ry:7,wash:Pyro.tint('ember',.64),seed:i+3}));
    if(sea.hand)P.thread(screen(arms[sea.hand.i][sea.hand.k]),screen(sea.hand.p),{a:.8,sag:2});
    const [u,v]=screen(sea.massCenter);
    P.circle(u,v,6,{w:2});P.knot(u,v,2.4);
    P.label(drive.selectedOptions[0].text,24,34,{size:22});
    const distance=Math.hypot(...sea.massCenter.map((n,i)=>n-origin[i]));
    if(sea.plasticity?.material){
      const ctx=el('bends').getContext('2d');
      ctx.clearRect(0,0,640,360);
      let written=0,saturated=0;
      sea.brain.lobes.forEach((l,i)=>l.material.forEach(({bend,rest},j)=>{
        if(Math.abs(rest)>.001)written++;
        if(Math.abs(rest)>=.34999)saturated++;
        for(const [row,x] of [[0,bend-rest],[1,rest]]){
          ctx.fillStyle=x<0?'#266679':'#9a441e';
          ctx.globalAlpha=Math.min(1,.08+Math.abs(x)*2.6);
          ctx.fillRect(j*20+1,row*192+i*21+1,18,19);
        }
      }));
      ctx.globalAlpha=1;
      if(sea.plasticity.rhythm){
        let size=0;
        for(const l of sea.brain.lobes)for(const c of l.rhythm)
          for(const w of c.weights)size+=Math.abs(w);
        el('size').textContent='Mean change per delayed contact '+(size/768).toFixed(3);
      }
      el('limit').textContent=saturated+' of 256 cells at the plastic limit';
      el('retained').textContent=written+' of 256 cells shifted their resting level by more than 0.001';
    }
    el('travel').textContent=(distance*100).toFixed(1)+' cm from birth / whole body';
    P.label((sea.t*.02).toFixed(1)+' s',790,34,{size:16});
    for(const [key,value] of Object.entries({hunger:1-sea.gut,energy:sea.energy,curiosity:sea.curiosity}))
      if(!el(key).matches(':active')) el(key).value=Math.round(100*value);
    el('stats').textContent=sea.meals+(sea.meals===1?' meal':' meals')+' · '+Math.hypot(...sea.d.qvel.slice(0,2)).toFixed(2)+' m/s at mouth · '+Math.round(100*sea.energy)+'% energy';
  }
  let last=performance.now(),acc=0;
  function frame(now){
    if(!paused)acc+=Math.min(.08,(now-last)/1000)*(slow ? .2 : 1);
    last=now;
    while(acc>=.02){
      follow();advance();acc-=.02;
      if(sea.t%4===0){trail.push(sea.massCenter);if(trail.length>70)trail.shift();}
    }
    draw();requestAnimationFrame(frame);
  }
  frame(last);
}
play().catch(e=>{el('hint').textContent='Could not load the tank. Serve docs over HTTP. '+e.message;console.error(e);});
