// Local rehearsal only. Keep the static Garden print independent of the moving rig.
(()=>{
  const words=byId('patternWords'), print=byId('print'), status=byId('gardenStatus');
  const recover=byId('recover'), recipe=byId('recipe'), reuse=byId('reuse');
  const ink=print.getContext('2d',{willReadFrequently:true});
  const restore=byId('restoreWords');
  let revision=0, source='';
  const family=byId('family'), yes=byId('linkYes'), no=byId('linkNo'), undo=byId('linkUndo');
  let search,answers=[],question;
  function refresh(){
    const result=Families.ask(search,answers);
    question=result.ask;
    family.hidden=false;
    yes.hidden=no.hidden=!question;
    undo.disabled=!answers.length;
    const count=result.candidates.length;
    byId('familyQuestion').textContent=question?
      count+' ways to share these forms. '+result.prompt:
      count?'One matching grouping in this search.':'No matching grouping. Review the answers.';
    recipe.textContent=count===1?result.candidates[0].text:
      answers.length?(result.candidates[0]?.text||''):search.inverse.text;
    reuse.hidden=!recipe.textContent;
  }
  function answer(observed){
    if(!question)return;
    answers.push({input:question,observed});
    refresh();
  }
  yes.onclick=()=>answer(true);
  no.onclick=()=>answer(false);
  undo.onclick=()=>{answers.pop();refresh();};
  function invalidate(){
    family.hidden=true;
    answers=[];question=null;search=null;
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
  byId('armsExample').onclick=()=>{
    if(restore.hidden)source=words.value;
    restore.hidden=false;
    words.value=[
      'A ray is a purple tentacle curling right with 4 suckers on the left.',
      'A wave is a purple tentacle curling right with 6 suckers on the left.',
      'Draw a ray beside a mirrored wave beside a wave.',
      'Give the second wave 4 suckers.'
    ].join('\n');
    byId('compose').click();
  };
  recover.onclick=async()=>{
    invalidate();
    const stamp=revision;
    recover.disabled=true;
    status.textContent='Checking the ink...';
    try{
      const result=await Families.read(ink.getImageData(0,0,print.width,print.height));
      if(stamp!==revision)return;
      search=result;refresh();
      status.textContent='Every pixel matched.';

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
