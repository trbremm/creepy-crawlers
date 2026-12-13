// Same scalar recurrence as volumes/rotate_recall.py. Cache unit responses.
// Linearity allows the three drives to be added after propagation.
(() => {
  const size=17**3, center=(size-1)/2, strides=[1,17,289];
  const adjacent=strides.flatMap(d=>[-1,1].map(sign=>
    Uint16Array.from({length:size},(_,i)=>{
      const x=Math.floor(i/d)%17;
      return i+((x+17+sign)%17-x)*d;
    })));
  const cache=new Map();
  function response(source,tick){
    const key=4*source+tick;
    if(!cache.has(key)){
      let f=new Float64Array(size), next=f.slice();
      const frames=[], [a,b,c,d,e,h]=adjacent;
      for(let t=0;t<100;t++){
        for(let i=0;i<size;i++){
          const sum=f[a[i]]+f[b[i]]+f[c[i]]+f[d[i]]+f[e[i]]+f[h[i]];
          next[i]=.92*(f[i]/2+sum/12);
        }
        if(t%4===tick) next[center+source]++;
        [f,next]=[next,f];
        if(t>=96) frames.push(f.slice());
      }
      cache.set(key,frames);
    }
    return cache.get(key);
  }
  function sample(source,tick,tap){
    const v=response(source,tick).map(f=>f[center+tap]-f[center-tap]);
    return [v[0]-v[2],v[1]-v[3]];
  }
  const angle=([x,y])=>Math.atan2(y,x);
  const reference=angle(sample(4,0,2));
  function listen(word,axis,moved,tilted,tuned,loud){
    const tap=tilted?-32:2*strides[axis];
    const total=[0,0];
    [4,moved?36:68,1156].forEach((source,i)=>{
      sample(source,word[i],tap).forEach((v,j)=>total[j]+=v*(i===1&&loud?10000:1));
    });
    const radians=angle(total)-(tuned?angle(sample(4,0,tap)):reference);
    return Math.hypot(...total)<1e-12?null:(Math.round(radians*2/Math.PI)+8)%4;
  }
  if(typeof module!=='undefined'){module.exports=listen;return;}
  const canvas=$('receiver'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx);
  const aims=[...$('aim').children], sends=[...$('send').children];
  let word,axis,moved,tilted,tuned,loud;
  function reset(){
    word=[0,2,1]; axis=0; moved=tilted=tuned=loud=false;
    render();
  }
  const project=([x,y,z])=>[360+63*(x-y),330+34*(x+y)-60*z];
  function textAt(s,x,y,n=30){
    ctx.fillStyle=Pyro.ink(1);ctx.textAlign='center';
    ctx.font='bold '+n+'px Georgia';ctx.fillText(s,x,y);
  }
  function render(){
    const answer=listen(word,axis,moved,tilted,tuned,loud);
    const target='XYZ'[axis];
    pen.ground(720,720,8);
    const points=[[4,0,0],moved?[2,2,0]:[0,4,0],[0,0,4]];
    points.forEach((p,i)=>{
      const [x,y]=project(p);
      pen.thread([360,330],[x,y]);
      for(let j=0;j<4;j++) pen.circle(x,y,34+j*9,{a:j===word[i] ? .92 : .22,w:j===word[i]?4:1});
      pen.ball(x,y,26);
      textAt(word[i],x,y+10);
      textAt('XYZ'[i]+(i===1&&loud?' ×10⁴':''),x,y+94);
    });
    const tap=tilted?[2,-2,0]:[0,1,2].map(i=>i===axis?2:0);
    const a=project(tap), b=project(tap.map(v=>-v));
    pen.seg(...a,...b,{w:6}); pen.knot(360,330,10);
    [a,b].forEach(([x,y],i)=>{
      pen.ball(x,y,22); textAt(i?'−':'+',x,y+9);
    });
    textAt('Heard '+(answer??'silence')+'   ·   '+target+' sent '+word[axis],360,667,36);
    $('time').textContent='Listening to '+target;
    $('status').textContent='Heard '+(answer??'silence')+' · '+target+' sent '+word[axis];
    $('setup').textContent=(tilted?'Diagonal mount':'Straight mount')+' · '+(tuned?'Local timing':'Original timing');
    $('moveY').textContent=moved?'Return Y':'Move Y';
    $('tilt').disabled=axis!==0;
    $('tilt').textContent=tilted?'Straighten':'Remount';
    $('tune').disabled=!tilted||tuned;
    $('loud').setAttribute('aria-pressed',String(loud));
    aims.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===axis)));
    sends.forEach((b,i)=>b.textContent='XYZ'[i]+' · '+word[i]);
  }
  aims.forEach((b,i)=>b.onclick=()=>{axis=i;tilted=tuned=false;render()});
  sends.forEach((b,i)=>b.onclick=()=>{word[i]=(word[i]+1)%4;render()});
  $('loud').onclick=()=>{loud=!loud;render()};
  $('moveY').onclick=()=>{moved=!moved;render()};
  $('tilt').onclick=()=>{tilted=!tilted;tuned=false;render()};
  $('tune').onclick=()=>{tuned=true;render()};
  $('restore').onclick=reset;
  let resume=true;
  function switchView(){
    const on=location.hash==='#listen';
    if(on){resume=running;running=false;}
    board.hidden=$('lifeControls').hidden=on;
    canvas.hidden=$('radio').hidden=!on;
    if(on) reset(); else play(resume);
  }
  addEventListener('hashchange',switchView);
  switchView();
})();
