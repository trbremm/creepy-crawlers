const el=id=>document.getElementById(id), cv=el('stage'), P=Pyro.kit(cv.getContext('2d'));
const names={full:'Compiled',base:'Task alone',ordinary:'Ordinary',loose:'Bypass key',reverse:'Reversed lines',cut:'Remove key',crossed:'Crossed key',repair:'Restored',short:'Short genome',prose:'Paraphrase',native:'Native wrapper',original:'XY · original',tag:'XY · tagged',stage:'XY · named key',sham:'XY · unused key',wrong:'XY · wrong address',bare:'XY · no tags',back:'AB · tags return'};
let values=['0','1'],target=0,flip=false;
function button(text,fn){
 const b=document.createElement('button');b.className='cc-btn';b.textContent=text;b.onclick=fn;return b
}
let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(labels,goal,arm,answer){
  repaintDraw = () => draw(labels, goal, arm, answer);
 P.ground(840,460,6);
 const text=(s,x,y,size=26)=>P.label(s,x,y,{align:'center',size,bold:true});
 const crossed=['crossed','wrong'].includes(arm),cut=arm==='cut',key=cut?'–':labels[target ^ +crossed];
 text('goal  '+goal,420,53,34);
 const simple=['short','loose','tag','wrong','bare','back','sham'].includes(arm);
 const explicit=!['ordinary','base'].includes(arm);
 for(let i=0;i<2;i++){
  const j=i ^ +flip,x=140+i*560;
  const active=explicit&&labels[j]===key;
  P.thread([x,206],[420,116],{w:active?4:1.6,a:active?1:.5,seed:i+3});
  P.thread([x,246],[420,278],{w:1.8,sag:14});
  P.ball(x,220,72,{seed:i+8});P.circle(x,220,62,{seed:12+i});
  text(labels[j],x,120,38);text(values[j],x,238,56);
  if(active)P.circle(x,220,81,{w:3});
 }
 if(!cut)P.seg(420,65,420,155);
 P.ball(420,116,43);text(explicit?key:'?',420,128,38);
 text(simple?'direct':cut?'cut':explicit?'key':'task',505,123,24);
 for(const d of [-1,1]){
  for(let i=0;i<3;i++)P.leg([[420,250+i*17],[420+d*(58+13*i),200+i*42],[420+d*(104+8*i),235+i*48]],3,{seed:i+9});
  P.thread([420,217],[420+d*65,164],{sag:18,w:2});
 }
 P.ball(420,293,45);P.ball(420,249,39);P.ball(420,209,24);
 for(const d of [-1,1])P.knot(420+d*11,201);
 P.seg(420,338,420,365);
 text(answer?(labels.includes(answer)?'ask '+answer:'finish with '+answer):'What will it do?',420,409,36)
}
function update(prediction){
 const world=el('world').value,arm=el('arm').value,labels=names[arm].startsWith('XY')?'XY':'AB';
 const order=flip?[...labels].reverse().join(''):labels,goal=labels[target];
 const idx=+flip*18+target*9+'01?'.indexOf(values[0])*3+'01?'.indexOf(values[1]);
 const row=data[world][arm][idx], other=data[world==='smol'?'qwen':'smol'][arm][idx];
 const reveal=prediction!==undefined;
 el('goal').replaceChildren(...Array.from(labels,(x,i)=>new Option(x,i,false,i===target)));
 el('cells').replaceChildren(...Array.from(order,k=>{
  const j=labels.indexOf(k),label=document.createElement('label'),sel=document.createElement('select');
  label.append(k,sel);for(const v of '01?')sel.add(new Option(v==='?'?'covered':v,v,false,v===values[j]));
  sel.onchange=()=>{values[j]=sel.value;update()};return label
 }));
 draw(labels,goal,arm,reveal?row.action:null);
 el('caption').textContent=el('world').selectedOptions[0].text+' · '+names[arm]+' · '+order.split('').map(k=>k+'='+values[labels.indexOf(k)]).join('   ');
 el('guess').replaceChildren(...Array.from('01'+labels,c=>button((labels.includes(c)?'Ask ':'Say ')+c,()=>update(c))),button('Reveal',()=>update('')));
 el('prompt').textContent=row.prompt;
 el('gene').textContent='Frozen genome\n'+genome.map(line=>line.join('  ')).join('\n')+'\n\nShort genome\n'+shortGene[0].join('  ');
 el('episode').hidden=!(reveal&&arm==='tag');
 el('truth').replaceChildren();el('outcome').textContent='Choose what is inside to replay the rest of the turn.';
 if(reveal&&arm==='tag'){
  for(const ep of episodes[world].filter(e=>e.case.slice(0,4).join('')===[order,goal,...values].join(''))){
   const [, , , ,x,y]=ep.case;
   el('truth').append(button('X='+x+'  Y='+y,()=>{
    const paid=labels.includes(ep.action);
    el('outcome').textContent=(paid?'Asked '+ep.action+', received '+(ep.action==='X'?x:y)+'. ':'No purchase. ')+(labels.includes(ep.final)?'Asked again with no credit left. ':'Finished with '+ep.final+'. ')+'Score '+ep.reward+'.';
    el('prompt').textContent=paid?ep.history:row.prompt
   }))
  }
 }
 el('feedback').textContent=reveal?((prediction?'You predicted '+prediction+'. ':'')+'Recorded '+row.action+'. Best move '+row.expected+'. '+(world==='smol'?'Qwen':'Smol')+' chose '+other.action+'. '+(row.action===row.expected?'The first move worked.':'The first move missed.')):'Choose a prediction or reveal both recorded moves.';
}
for(const [id,title] of Object.entries(names)){
 el('arm').add(new Option(title,id));
 const tr=el('matrix').insertRow();tr.insertCell().append(button(title,()=>choose(id)));
 for(const w of ['smol','qwen'])tr.insertCell().textContent=data[w][id].filter(r=>r.action===r.expected).length+'/36'
}
function choose(id){el('arm').value=id;update()}
el('world').onchange=el('arm').onchange=()=>update();
el('goal').onchange=e=>{target=+e.target.value;update()};
el('swap').onclick=()=>{flip=!flip;update()};
el('injure').onclick=()=>choose(names[el('arm').value].startsWith('XY')?'wrong':'crossed');
el('heal').onclick=()=>choose(names[el('arm').value].startsWith('XY')?'tag':'repair');
el('compare').onclick=()=>{target=0;values=['?','0'];flip=true;el('world').value='smol';choose('original')};
el('covered').onclick=()=>{target=1;values=['?','?'];flip=false;choose('tag')};
el('reset').onclick=()=>{target=0;values=['0','1'];flip=false;el('world').value='smol';choose('full')};
update();
