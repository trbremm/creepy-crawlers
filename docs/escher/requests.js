// Chomsky supplies shift/reduce decisions. This lexicon and the lowering
// rules give the tokens their meaning. No changes until all clauses pass.
const reader=develop(languagePupil.board,languagePupil.state);
const words=new Map();
function word(kind,value,...names) {
  for(const name of names) words.set(name,{kind,value});
}
word('draw',null,'draw','show','show me','paint','sketch','illustrate','put');
word('subject','moth','moon moth','moth','moths','moon moths');
word('subject','insect','winged creature','winged insect','insect','bug','bugs','insects');
word('subject','fish','fish','jointed fish');
word('subject','barbell','barbell','barbells');
word('under',null,'under','beneath','behind','with','in','beneath the surface of');
word('over',null,'over','on','on top of');
word('lamp',null,'with light from','with the light from','light from','lit from','shine light from','move the sun to');
word('and',null,'and','and then','then');
word('effect','glass','glass','a lens','a glass lens','a drop of glass','a magnifying glass','a glass bead');
word('effect','silver','silver','polished silver','metal','a mirror');
word('effect','water','water','ripples','waves','interference','the waves','the ripples');
word('effect','paper','bare paper','paper');
word('effect','them','them','both');
word('effect','it','it');
word('move',null,'move','attach','shift');
word('wings',null,'wings','wing pair');
word('at',null,'to segment','onto segment','to the segment','on segment');
word('release',null,'release','detach','free');
word('weight','left','left weight','left plate');
word('weight','right','right weight','right plate');
word('weight','unknown','weight','plate');
word('cancel',null,'cancel','cancel out');
['right','lower right','below','lower left','left','upper left','above','upper right'].forEach((d,i)=>
  word('direction',45*i,d,d.replace('upper','top').replace('lower','bottom')));
word('direction',270,'above','top','overhead','up above');
word('direction',90,'bottom');
'zero one two three four five six seven eight nine ten'.split(' ').forEach((v,i)=>word('qty',i,v));

function lex(text) {
  const clean=text.toLowerCase().trim().replace(/^please +/,'').replace(/[.!?]$/,'')
    .replace(/[,;] *(?:and +)?/g,' and ').replace(/-/g,' ');
  if(!clean||clean.length>240||/[^a-z0-9\s]/.test(clean)) throw Error('Try a short drawing request.');
  const input=clean.split(/\s+/), tokens=[];
  for(let i=0;i<input.length;) {
    let entry;
    for(let n=Math.min(4,input.length-i);n>0;n--) {
      entry=words.get(input.slice(i,i+n).join(' '));
      if(entry) {i+=n;break;}
    }
    if(!entry) {
      const term=input[i++];
      if(['a','an','the'].includes(term)) continue;
      if(/^\d{1,3}$/.test(term)) entry={kind:'qty',value:Number(term)};
      else throw Error('I don’t know “'+term+'”. Try the examples.');
    }
    tokens.push(entry);
  }
  return tokens;
}

function readRequest(text) {
  const tokens=lex(text);
  const parse=reader.parse(tokens.map(t=>languagePupil.tokens.indexOf(t.kind)),languagePupil.tool);
  if(!parse.ok) throw Error('I couldn’t connect those words. Try one of the examples.');
  function lower(node) {
    if(typeof node==='number') return tokens[node].value;
    const [rule,...children]=node, [a,b,c,d,e]=children.map(lower);
    switch(rule) {
      case 1:return [a];
      case 2:return [...a,c];
      case 3:return a;
      case 4:return {...a,sun:c};
      case 5:return {sun:b};
      case 6:return {mount:d};
      case 7:return {release:b};
      case 8:return {cancel:b};
      case 9:return {mode:b};
      case 10:return {mode:c,waves:b};
      case 11:return {subject:b,count:1};
      case 12:return {subject:c,count:b};
      case 13:
        if(a.mode) throw Error('Choose a single material.');
        return {...a,mode:c};
      case 14:return {subject:d,count:1,mode:b};
      case 15:return {subject:e,count:1,mode:c,waves:b};
      case 16:
        if(a.mode) throw Error('Choose a single material.');
        return {...a,mode:d,waves:c};
      default:throw Error('Unsupported clause.');
    }
  }
  const plan={};
  for(const clause of lower(parse.tree)) {
    for(const [key,value] of Object.entries(clause)) {
      if(Object.hasOwn(plan,key)) throw Error('Give one instruction for each control.');
      if(key==='cancel') {
        const active=plan.mode??(plan.subject?'paper':medium.mode);
        if(!['them','water'].includes(value)||active!=='water')
          throw Error('I need a pair of ripples to cancel. Try “Show two ripples and cancel them”.');
      }
      plan[key]=value;
    }
  }
  if(plan.mode && !['glass','water','paper','silver'].includes(plan.mode))
    throw Error('Which material should I draw?');
  if(plan.waves!==undefined && (plan.mode!=='water'||plan.waves!==2))
    throw Error('I can combine two ripples.');
  if(plan.count!==undefined && ![1,2].includes(plan.count))
    throw Error('Choose one or two subjects.');
  if(plan.mount!==undefined && ((plan.subject||subject.value)!=='insect'||plan.mount<1||plan.mount>6))
    throw Error('Choose the winged creature and a segment from 1 to 6.');
  if(plan.release && ((plan.subject||subject.value)!=='barbell'||plan.release==='unknown'||(plan.count??(state.pair?2:1))!==1))
    throw Error('Choose one barbell and say left or right weight.');
  return plan;
}

function executeRequest(plan) {
  if(plan.subject) {
    subject.value=plan.subject;
    state.pair=plan.count===2;
    byId('pair').textContent=state.pair?'Draw alone':'Add a friend';
    byId('crowd').hidden=byId('depth').disabled=!state.pair;
    changeSubject();
  }
  if(plan.subject||plan.mode) Object.assign(medium,{mode:plan.mode||'paper',gap:210,reverse:false,plain:false});
  if(plan.cancel) Object.assign(medium,{gap:0,reverse:true});
  for(const name of ['sun','mount']) if(plan[name]!==undefined) byId(name).value=state[name]=plan[name];
  if(plan.release) {
    byId('release').value=state.release=plan.release;
    byId('travel').value=state.travel=1;
    state.time=Math.acos(1-1/.75)/1.4;
  }
  syncMedium();redraw();
  const labels=[subject.selectedOptions[0].textContent+(state.pair?' × 2':''),
    byId('medium').selectedOptions[0].textContent, 'light '+state.sun+'°'];
  if(plan.mount) labels.push('segment '+state.mount);
  if(plan.release) labels.push(plan.release+' released');
  if(plan.cancel) labels.push('opposite waves together');
  return labels.join(' · ');
}

function drawSketch(next){
  sketch=next;
  if(!subject.querySelector('[value=sketch]'))subject.add(new Option('My sketch','sketch'));
  executeRequest({subject:'sketch',mode:next.mode,sun:next.sun});
  byId('response').textContent='Sketch · '+next.scene.map(o=>[o.paint,o.kind,o.bend,o.anchor,
    ...o.marks.map(m=>m.count+' '+m.name+' '+m.side)].filter(Boolean).join(' ')).join(' · ');
}

byId('say').onsubmit=event=>{
  event.preventDefault();
  if(byId('learned')?.checked)return previewEar();
  let plan;
  try {
    const text=byId('request').value;
    const next=describe(text);
    if(next)return drawSketch(next);
    plan=readRequest(text);
  }
  catch(error) {byId('response').textContent=error.message;return;}
  byId('response').textContent=executeRequest(plan);
};
for(const text of ['Draw a moon moth under glass with light from the upper left.',
    'Show two ripples over the fish.','Show two ripples and cancel them.',
    'Draw a barbell and release the left weight.',
    'Draw a winged creature and move the wings to segment five.',
    'Sketch two moths under polished silver.',...descriptions]) {
  const b=document.createElement('button');
  b.type='button';b.className='cc-btn';b.textContent=text;
  b.onclick=()=>{byId('request').value=text;byId('request').focus();};
  byId('phrases').append(b);
}

byId('saveInk').href='#';
byId('saveInk').onclick=()=>{byId('saveInk').href=paper.toDataURL();};
if(location.hash==='#describe'){
  byId('request').value=descriptions[0];
  byId('say').requestSubmit();
}
