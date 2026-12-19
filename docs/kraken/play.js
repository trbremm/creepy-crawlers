import '../style/inward-arbor.js';
import {sensitivity} from './curiosity.js';
import {effective} from './reward.js';
import load from '../tentacle/mujoco.js';
import {rates} from './forecast.js';
import {Sea} from './free.js';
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
  const [arbor,local]=await Promise.all([json('inward.json'),json('local.json')]);
  const selector=el('brain');
  const requested=new URLSearchParams(location.search).get('brain');
  selector.value=['original','forecast','glands','reward','satisfaction','curious','edge','center','plastic'].includes(requested)?requested:'curious';
  const sea=new Sea(mj,tent.xml[8],birth.nodes);
  const drive=el('drive');
  const requestedDrive=new URLSearchParams(location.search).get('drive');
  drive.value=['jet','off'].includes(requestedDrive)?requestedDrive:'arms';
  let origin;
  const recent=[];
  function rebirth(){
    sea.plasticity=({original:null,forecast:genes,glands:{...genes,glands},
      reward:{...genes,glands,reward},satisfaction:{...genes,glands,reward,satisfaction},
      plastic:{...genes,glands,reward,satisfaction,curiosity,arbor:{...arbor,origin:'edge'},local},
      edge:{...genes,glands,reward,satisfaction,curiosity,arbor:{...arbor,origin:'edge'}},
      center:{...genes,glands,reward,satisfaction,curiosity,arbor:{...arbor,origin:'center'}},
      curious:{...genes,glands,reward,satisfaction,curiosity}})[selector.value];
    el('writeControl').hidden=!sea.plasticity?.local;
    el('holdWrites').checked=false;
    el('growthStatus').hidden=!sea.plasticity?.arbor;
    el('growthStatus').textContent='Waiting for the first joint movements.';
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
    sea.drive=drive.value;sea.reset();origin=sea.massCenter;trail=[];cursor=0;pointer=null;recent.length=0;
    el('accuracy').textContent='Waiting for the first two samples.';
  }
  function advance(){
    if(!sea.plasticity){sea.step();return;}
    sea.brain.cut.local=el('holdWrites').checked;
    sea.brain.cut.rates=el('clamp').checked?Array(8).fill(genes.rate):null;
    sea.brain.cut.noInterest=el('noInterest').checked;
    sea.brain.cut.bypass=el('bypass').checked;
    sea.brain.cut.blockReward=el('blockReward').checked;
    sea.brain.cut.freeze=el('freeze').checked;
    sea.brain.cut.mute=el('mute').checked;
    const prior=sea.brain.lobes.map(l=>l.learn.slice(8,16).map(p=>[p.forecast,p.last,p.last+p.delta]));
    sea.step();
    if(sea.brain.arbor&&sea.t%6===0){
      const {births,lanes}=sea.brain.arbor.state;
      const done=Object.keys(lanes).filter(i=>lanes[i].on.slice(0,7).every(Boolean));
      el('growthStatus').textContent=births.length+' / '+arbor.budget+' new cells. '+
        (done.length?'Joint signals meet motor feedback in arms '+done.map(i=>Number(i)+1).join(', ')+'.':births.length===arbor.budget?'No path joined before the cells ran out.':'Branches are still growing.');
    }
    if(sea.brain.local&&sea.t%6===0){
      const [branches,motors]=sea.brain.local.counts();
      el('growthStatus').textContent+=' Adjusted '+branches[1]+' of '+branches[0]+
        ' branch sites and '+motors[1]+' of '+motors[0]+' arm outputs. '+
        (branches[2]+motors[2])+' local changes.';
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
  el('reset').onclick=selector.onchange=drive.onchange=rebirth;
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
    if(mode==='food')sea.place(cursor++%8,p);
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
