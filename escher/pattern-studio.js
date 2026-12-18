// Local rehearsal only. Keep the static Garden print independent of the moving rig.
(()=>{
  const words=byId('patternWords'), print=byId('print'), status=byId('gardenStatus');
  const recover=byId('recover'), recipe=byId('recipe'), reuse=byId('reuse');
  const ink=print.getContext('2d',{willReadFrequently:true});
  const restore=byId('restoreWords');
  let revision=0, source='';
  function invalidate(){
    revision++;
    recipe.textContent=status.textContent='';
    reuse.hidden=recover.disabled=true;
  }
  words.oninput=invalidate;
  byId('compose').onclick=()=>{
    invalidate();
    try{
      const steps=Garden.parse(words.value);
      const plan=Garden.compile(steps,steps.map(()=>24));
      const sheet=print.cloneNode();
      const frames=Garden.render(sheet,plan);
      ink.drawImage(sheet,0,0);
      print.hidden=recover.disabled=false;
      status.textContent='Marks per copy '+frames.map(f=>f?.pins.length||0).join(' / ');
    }catch(error){status.textContent=error.message;}
  };
  recover.onclick=async()=>{
    const stamp=revision;
    recover.disabled=true;
    status.textContent='Checking the ink...';
    try{
      const result=await describeInk(ink.getImageData(0,0,print.width,print.height));
      if(stamp!==revision)return;
      recipe.textContent=result.text;
      status.textContent='Every pixel matched.';
      reuse.hidden=false;
    }catch(error){if(stamp===revision)status.textContent=error.message;}
    finally{if(stamp===revision)recover.disabled=false;}
  };
  reuse.onclick=()=>{
    if(restore.hidden)source=words.value;
    restore.hidden=false;
    words.value=recipe.textContent;
    byId('compose').click();
  };
  restore.onclick=()=>{
    words.value=source;
    restore.hidden=true;
    byId('compose').click();
  };
  if(location.hash==='#patterns'){
    byId('patterns').open=true;
    byId('compose').click();
  }
})();
