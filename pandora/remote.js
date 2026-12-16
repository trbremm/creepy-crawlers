(()=>{
  const el=id=>document.getElementById(id);
  const panel=el('pilot'), go=el('goT1'), stop=el('haltT1'), msg=el('runState');
  const home=panel.parentNode;
  const deck=window.boltDeck;
  const switches=new Map();
  let changing=false;
  async function change(key,on){
    if(changing)return;
    changing=true;
    const hint=el('senseHint');
    const buttons=panel.querySelectorAll('#senses button');
    buttons.forEach(b=>b.disabled=true);
    try{
      const s=await send({op:'sense',key,on});
      renderSenses(s);
      hint.textContent=deck?'Saved · incoming levels stay visible.':'A dot marks input received this run. Changes carry over to the next run.';
    }catch{hint.textContent='Change unconfirmed. Check the switches again.';}
    finally{changing=false;buttons.forEach(b=>b.disabled=b.classList.contains('unmapped'));}
  }
  el('cutAll').onclick=()=>change('all');
  el('restoreAll').onclick=()=>change('reset');
  function renderSenses(s){
    for(const [id,label] of Object.entries(s.labels||{})){
      if(!switches.has(id)){
        const b=document.createElement('button'),title=document.createElement('span');
        title.textContent=label;b.append(title);b.id='sense-'+id;
        b.setAttribute('aria-label',label);
        deck?.channel(b,id,label);
        b.onclick=()=>change(id,b.getAttribute('aria-pressed')!=='true');
        switches.set(id,b);el('senseList').append(b);
      }
      const button=switches.get(id);
      button.setAttribute('aria-pressed',String(!s.off.includes(id)));
      button.classList.toggle('seen',s.seen.includes(id));
    }
    if(s.labels)el('senseCount').textContent=(switches.size-s.off.length)+' / '+switches.size+' on';
    deck?.update(s);
  }
  let state, lease, pending=false, seq=0, timer;
  async function send(data){
    const res=await fetch('/t1',data?{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(data),keepalive:data.op==='stop',signal:AbortSignal.timeout(1400)}:
      {signal:AbortSignal.timeout(1800)});
    if(!res.ok)throw Error('control');
    return res.json();
  }
  function show(s){
    state=s;
    if(!s)return;
    if(!deck){
      panel.hidden=false;
      el('quickBrain').textContent=s.brains[s.active?s.brain:(s.brains.spark?'spark':'rings')];
    }
    if(!s.active)lease=null;
    document.body.classList.toggle('runningT1',s.active);
    const target=s.active&&!deck?document.body:home;
    if(panel.parentNode!==target)target.append(panel);
    msg.textContent=s.status;
    if(!deck){
      el('distance').textContent=s.cm+' cm';
      el('openDeck').hidden=s.active;
    }
    go.disabled=pending||s.active;
    if(!changing)renderSenses(s);
  }
  async function poll(){
    if(pending)return;
    const id=++seq;
    try{
      const s=await send(lease&&!document.hidden?{op:'pulse',lease}:null);
      if(id===seq)show(s);
    }catch{
      if(id===seq){go.disabled=true;msg.textContent='Connection lost · check Yin';}
    }
  }
  async function action(op){
    const id=++seq;
    pending=true;go.disabled=true;
    if(op==='stop')lease=null;
    msg.textContent=op==='stop'?'Requesting stop…':'Connecting…';
    try{
      const s=await send(op==='stop'?{op}:{op,ticket:state.ticket,brain:deck?.selected()||(state.brains.spark?'spark':'rings')});
      if(id!==seq)return;
      if(op!=='stop'&&s.active)lease=s.lease;
      show(s);
    }catch{
      msg.textContent='Command unconfirmed · check Yin';
    }finally{if(id===seq){pending=false;clearTimeout(timer);loop();}}
  }
  go.onclick=()=>action('start');
  stop.onclick=()=>action('stop');
  function leave(){if(lease)action('stop');}
  addEventListener('pagehide',leave);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)leave();});
  async function loop(){
    const before=seq;
    await poll();
    if(seq===before+1&&!pending&&state!==null)timer=setTimeout(loop,lease?350:state?.active?600:2000);
  }
  loop();
})();
