// Activated only by the local Pandora handler. Draw never calls the hive.
if(document.documentElement.dataset.pandora==='local'){
  const original=byId('request'), answer=byId('answer'), choose=byId('choose');
  const consult=byId('consult'), reply=byId('reply'), dialogue=byId('dialogue');
  const clarify=byId('clarify'), review=byId('review'), draft=byId('draft');
  byId('pandoraSketch').hidden=false;
  let rig=false, offered='', source='', resolved='', answers=[], generation=0;
  function reset(){
    generation++;
    answers=[];
    source=original.value;
    resolved=source;rig=false;
    dialogue.textContent='';
    clarify.hidden=review.hidden=true;
    consult.disabled=reply.disabled=false;
  }
  original.addEventListener('input',reset);
  byId('phrases').addEventListener('click',reset);
  async function ask(next){
    const stamp=++generation;
    consult.disabled=reply.disabled=true;
    review.hidden=true;
    dialogue.textContent='Reading your description locally. This may take a minute.';
    try{
      const response=await fetch('/draft',{method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({original:source,answers:next})});
      if(!response.ok)throw Error('Local service busy or unavailable. Try again or use Draw.');
      const result=await response.json();
      if(stamp!==generation||source!==original.value)return;
      if(result.status==='error')throw Error(result.question);
      answers=next;
      resolved=result.request;
      clarify.hidden=result.status!=='clarify';
      dialogue.textContent='Working description — '+result.request;
      if(!clarify.hidden){
        byId('question').textContent=result.question+' (“'+result.phrase+'”)';
        choose.replaceChildren(new Option('Choose…',''),...result.options.map(t=>new Option(t,t)));
        choose.hidden=!result.options.length;
        answer.hidden=!choose.hidden;
        answer.value='';
        (choose.hidden?answer:choose).focus();
      }else{
        rig=!!result.rig;
        draft.value=offered=result.draft;
        review.hidden=false;
        dialogue.textContent+=result.missing.length?
          ' Check missing details before drawing — '+result.missing.join(', '):
          ' Check the objects, sides and counts. The hive may have guessed.';
        if(result.defaults.length)dialogue.textContent+=' New wording or defaults — '+result.defaults.join(', ');
        draft.focus();
      }
    }catch(error){
      if(stamp===generation)dialogue.textContent=error.message;
    }finally{
      if(stamp===generation)consult.disabled=reply.disabled=false;
    }
  }
  const terms=byId('terms'),name=byId('partName');
  async function memory(op,values={}){
    const res=await fetch('/draft',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({op,...values})});
    if(!res.ok)throw Error('Shelf unavailable. Try again.');
    const data=await res.json();
    if(data.status==='error')throw Error(data.question);
    return data;
  }
  function button(label,fn){
    const el=document.createElement('button');
    el.type='button';el.className='cc-btn';el.textContent=label;el.onclick=fn;
    return el;
  }
  function showDraft(value,note){
    dialogue.textContent=note;
    draft.value=offered=value;
    clarify.hidden=true;review.hidden=false;
  }
  function list(rows){
    terms.replaceChildren();
    for(const row of rows){
      const item=document.createElement('p');
      item.textContent=(row.approved?'':'Proposed by '+row.source+' ')+row.phrase+' = '+row.meaning;
      item.append(button('Review',()=>{
        original.value=row.evidence||row.phrase;reset();name.value=row.phrase;
        showDraft(row.meaning,'From '+row.source+' \u00b7 '+row.created);
      }),button('Forget',async()=>{
        try{list((await memory('forget',{id:row.id})).rows);}
        catch(e){dialogue.textContent=e.message;}
      }));
      terms.append(item);
    }
  }
  byId('memory').ontoggle=async e=>{
    if(e.target.open)try{list((await memory('list')).rows);}
    catch(err){dialogue.textContent=err.message;}
  };
  async function save(phrase,meaning,evidence){
    try{
      if(!phrase.trim()||!describe(meaning))throw Error('Name the sketch and check its words.');
      const result=await memory('save',{name:phrase,meaning,original:evidence});
      list(result.rows);
      if(original.value===evidence)dialogue.textContent='Saved locally as '+phrase;
    }catch(e){dialogue.textContent=e.message;}
  }
  byId('teach').onclick=()=>save(name.value,review.hidden?original.value:draft.value,original.value);
  consult.onclick=async()=>{
    reset();
    const stamp=generation;
    try{
      const data=await memory('find',{text:source});
      if(stamp!==generation)return;
      const seen=new Set();
      const matches=data.candidates.filter(m=>{
        const k=JSON.stringify([m.phrase,m.meaning]);
        if(seen.has(k))return false;
        seen.add(k);return true;
      });
      if(!matches.length)return ask([]);
      dialogue.textContent='Use a saved meaning or ask for a new translation? ';
      for(const m of matches)dialogue.append(button(m.phrase+' = '+m.meaning,()=>{
        let expanded=m.meaning;

        const prefix=m.prefix.replace(/^(?:draw|sketch|show|paint)?\s*(?:an? )?/i,'').trim();
        const tail=m.suffix;
        const clauses=expanded.split('.');
        if(prefix||tail){
          if(prefix){
            if(colorWord.test(prefix))clauses[0]=clauses[0].replace(colorWord,'');
            clauses[0]=prefix+' '+clauses[0].replace(/^draw an? /i,'');
          }
          if(tail)clauses[0]+=' '+tail.replace(/\.$/,'');
          expanded=clauses.join('.');
        }
        showDraft(expanded,'Using '+m.phrase+' from '+m.source+'. Check the changes before drawing.');
      }));
      dialogue.append(button('New translation',()=>ask([])));
    }catch(e){dialogue.textContent=e.message;}
  };
  reply.onclick=()=>{
    const value=(choose.hidden?answer:choose).value.trim();
    if(value)ask([...answers,value]);
  };
  answer.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();reply.click();}};
  byId('earChallenge')?.addEventListener('click',reset);
  byId('useDraft').onclick=()=>{
    if(source!==original.value||review.hidden)return;
    try{
      if(typeof resetEar==='function')resetEar();
      if(rig)byId('response').textContent=executeRequest(readRequest(draft.value));
      else{
        const next=describe(draft.value);
        if(!next)throw Error('Use a sketch shape in the draft.');
        drawSketch(next);
      }
      if(!rig&&byId('remember').checked){
        if(draft.value===offered)save(resolved,draft.value,source);
        else dialogue.textContent='Edited draft. Name it on the language shelf to keep it.';
      }
    }catch(e){dialogue.textContent=e.message;}

  };
  const b=document.createElement('button');
  b.type='button';b.className='cc-btn';
  b.textContent='Try a hive description';
  b.onclick=()=>{
    original.value='A sea creature reaches up with a violet feeler that hooks to the right, lined with several little suction cups on its left flank.';
    reset();original.focus();
  };
  consult.after(b);
}
