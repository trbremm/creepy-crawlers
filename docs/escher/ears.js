// Independent of lex(), readRequest() and describe(). All features come from practice.
const ears=[earPupil.heads,tripleHeads].map(list=>
  list.map(h=>({...h,brain:developEar(earPupil.board,h.state)})));
function hearEnglish(text,width=2) {
  const tokens=text.toLowerCase().match(/[a-z0-9]+/g)||[];
  const seen=new Set(tokens);
  for(let i=1;i<tokens.length;i++) seen.add(tokens[i-1]+' '+tokens[i]);
  if(width===3) for(let i=2;i<tokens.length;i++) seen.add(tokens.slice(i-2,i+1).join(' '));
  const plan={};
  for(const {brain,key,grid,classes} of ears[width-2]) {
    const {action}=brain.look(grid.map(f=>Number(seen.has(f))));
    if(action>=classes.length || (key==='reject' && action)) return null;
    if(action) plan[key]=classes[action];
  }
  return Object.keys(plan).length ? plan : null;
}

// Keep scoring separate from the drawing interface. Only the user accepts a guess.
const earSwitch=byId('learned'), applyEar=byId('applyEar');
let earGuess=null;
function resetEar() {
  earGuess=null;
  applyEar.hidden=true;
  byId('response').textContent='';
  byId('earHint').hidden=!earSwitch.checked;
  byId('drawRequest').textContent=earSwitch.checked?'Check the guess':'Draw';
}
function usableGuess(p) {
  const target=p.subject||subject.value;
  return (!p.mount || target==='insect') &&
    (!p.release || (target==='barbell' && (p.subject || !state.pair))) &&
    (!p.cancel || (p.mode==='water' && p.waves===2)) &&
    (!p.waves || p.mode==='water') && (!p.count || p.subject);
}
function previewEar() {
  resetEar();
  const p=hearEnglish(byId('request').value,+byId('earWidth').value);
  if(!p || !usableGuess(p)) {
    byId('response').textContent='No usable guess. Try naming the drawing and one change.';
    return;
  }
  const labels=[p.subject||subject.selectedOptions[0].textContent];
  if(p.mode) labels.push(p.mode);
  if(p.sun!==undefined) labels.push('light '+p.sun+'°');
  if(p.waves) labels.push('two ripples');
  if(p.cancel) labels.push('cancel waves');
  if(p.mount) labels.push('wings on segment '+p.mount);
  if(p.release) labels.push('release '+p.release+' weight');
  byId('response').textContent='My guess · '+labels.join(' · ');
  earGuess={p,text:byId('request').value,subject:subject.value};
  applyEar.hidden=false;
}
applyEar.onclick=()=>{
  if(!earSwitch.checked || !earGuess || earGuess.text!==byId('request').value ||
     earGuess.subject!==subject.value || !usableGuess(earGuess.p)) return resetEar();
  const plan=earGuess.p;
  resetEar();
  byId('response').textContent=executeRequest(plan);
};
earSwitch.onchange=resetEar;
byId('earWidth').onchange=resetEar;
byId('earChallenge').onclick=()=>{
  byId('request').value='Show a barbell with light from the right and release the left weight.';
  previewEar();
};
byId('request').addEventListener('input',resetEar);
byId('phrases').addEventListener('click',resetEar);
subject.addEventListener('change',resetEar);
if(location.hash==='#ears') {
  earSwitch.checked=true;
  byId('request').value='Could you sketch a fish beneath glass?';
  resetEar();
}
