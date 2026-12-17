'use strict';
(() => {
const $ = id => document.getElementById(id);
const canvas = $('board'), P = Pyro.kit(canvas.getContext('2d'));
const names = ['a','b','q','old'], leaves = [...names,0,1];
const bits = {a:1,b:0,q:0,old:0};
const examples = {
  Remember: [['pick','b',0,['pick','a',1,'old']], 'A writes. B clears even when A is on. The last thread brings yesterday’s answer back.'],
  Route: [['pick','q','a','b'], 'Q chooses which book to fetch or which register to read. The address itself is supplied.'],
  Digit: [['digit','a','b','q'], 'Add A and B. Switch Q between the low bit and the carry. What happens when both inputs are on?'],
  Relay: [['digit','q','b',['digit','q','a','b']], 'Two digit rules route A or B. Switch Q with A and B different. Can you tell this from Route?'],
  Grant: [['pick','a',['pick','b',0,1],0], 'A asks for a worker. B says busy. This tests permission once. Who marks the worker busy?'],
  Carry: [['both','a','b'], 'A carry needs two ones. Try routing B when A is on and zero otherwise.'],
  Sum: [['xor','a','b'], 'Add two bits. This is the low bit. Use both for the carry.'],
  Alternate: [['pick','a',['pick','old',0,1],'old'], 'Keep A on and step to alternate. Turn A off to hold the beat.']
};
const rules = new Map(Object.entries(globalThis.SHELF)), saved = new Map(), cuts = new Set();
const glossary = {
  pick:'If the first bit is one, take the second. Otherwise take the third.',
  digit:'Add the first two bits. The third selects carry when one and sum when zero.',
  nand:'Zero only when both inputs are one.',
  both:'One when both inputs are one.',
  xor:'One when the inputs disagree.'
};
let tree, nodes, current, tick = 0, selected = 'pick';
const arity = name => Math.log2(rules.get(name).length);
function button(parent,label,action) {
  const b = document.createElement('button');
  b.textContent = label;
  b.className = 'cc-btn';
  b.onclick = action;
  $(parent).append(b);
  return b;
}
function guard(ok,msg) { if (!ok) throw Error(msg); }
function attempt(fn) {
  $('message').textContent = '';
  try { fn(); } catch(e) { $('message').textContent = e.message; }
}
function compile(expr) {
  const list = [];
  let count = 0;
  function walk(x,level,path) {
    guard(level <= 5, 'Too deep. Fold a smaller tree first.');
    const node = {path, children:[], name:x};
    if (Array.isArray(x)) {
      const [gate,...args] = x;
      guard(rules.has(gate),'Unknown rule. Choose a name on the shelf.');
      guard(arity(gate) === args.length, gate+' needs '+arity(gate)+' inputs.');
      node.name = gate;
      node.children = args.map((arg,i) => walk(arg,level+1,[...path,i+1]));
      node.rank = 1+Math.max(...node.children.map(n=>n.rank));
      node.row = node.children.reduce((sum,n)=>sum+n.row,0)/args.length;
    } else {
      guard(leaves.includes(x),'Use a, b, q, old, 0 or 1 as leaves.');
      guard(count < 8,'The drawing fits eight leaves. Fold a branch first.');
      node.row = count++;
      node.rank = 0;
    }
    list.push(node);
    return node;
  }
  const root = walk(expr,0,[]);
  for (const n of list) {
    n.x = 78+550*n.rank/Math.max(1,root.rank);
    n.y = 56+(n.row+.5)*490/count;
  }
  return list;
}
function evaluate(list,input,removed) {
  for (const n of list) {
    const args = n.children.map(c=>c.value);
    if (!args.length) n.value = input[n.name] ?? n.name;
    else if (removed.has(n.name) || args.includes(null)) n.value = null;
    else n.value = Number(rules.get(n.name)[parseInt(args.join(''),2)]);
  }
  return list.at(-1).value;
}
globalThis.addEventListener?.('davinci-redraw', () => draw());
function draw() {
  current = evaluate(nodes,bits,cuts);
  P.ground(800,600);
  const label = (text,x,y,size=23) => P.label(String(text),x,y,{size,align:'center',base:'middle',bold:true});
  label('inputs',78,31); label('step '+(tick+1),400,31); label('answer',730,31);
  const root = nodes.at(-1);
  function thread(n,x,y) {
    const points = [[n.x,n.y],[(n.x+x)/2,(n.y+y)/2+7],[x,y]];
    if (n.value) P.tube(points,4,{seed:n.x});
    else P.thread(points[0],points[2],{w:2,a:.5});
    if (n.value) P.ball(...points[1],8,{wash:Pyro.tint('ember',.75)});
  }
  for (const n of nodes) for (const child of n.children) thread(child,n.x,n.y);
  thread(root,737,root.y);
  for (const n of [...nodes,{name:'',x:737,y:root.y,value:current}]) {
    const {x,y,value,name} = n;
    P.ball(x,y,45,{ry:27,n:36,wash:value ? Pyro.tint('ember',.5) : null,seed:x+y});
    const caption = typeof name==='number' ? name : [name,value ?? '×'].join(' ');
    label(caption,x,y,name ? 22 : 32);
  }
  label('old = '+bits.old+'     →     '+(current ?? 'cut'),400,570,26);
  $('read').textContent = 'Steps '+tick+' · old '+bits.old+' · next '+(current ?? 'blocked by a missing rule');
  $('step').disabled = $('fold').disabled = current === null;
  for (const k of names.slice(0,3)) {
    $(k).setAttribute('aria-pressed',String(!!bits[k]));
    $(k).textContent = k.toUpperCase()+' '+bits[k];
  }
}
function choose(k) {
  selected = k;
  $('gates').replaceChildren();
  for (const name of rules.keys()) {
    const b = button('gates',name+(cuts.has(name)?' ×':''),()=>choose(name));
    b.setAttribute('aria-pressed', String(k===name));
  }
  $('contract').textContent = (glossary[k] ?? arity(k)+' bits in, one bit out.')+' Table '+rules.get(k);
  const uses = Object.entries(examples).filter(([, [x]])=>x.flat(Infinity).includes(k)).map(([title])=>title);
  for (const [name,x] of saved) if ([x].flat(Infinity).includes(k)) uses.push(name);
  $('uses').textContent = uses.length ? 'Inside '+uses.join(', ') : 'Try connecting this rule.';
  $('cut').textContent = cuts.has(k)?'Restore rule':'Remove rule';
  $('ports').replaceChildren();
  const defaults = saved.has(k)?names:arity(k)===3?['q','a','b']:names;
  for (let i=0;i<arity(k);i++) {
    const s = document.createElement('select');
    s.setAttribute('aria-label','Input '+(i+1));
    for (const v of [...leaves,'tree']) s.add(new Option(v,v));
    s.value = defaults[i];
    $('ports').append(s);
  }
}
function load(x,hint='Your circuit. Step to store its answer.') {
  nodes = compile(x);
  tree = x;
  $('dna').value = JSON.stringify(x);
  $('hint').textContent = hint;
  $('openPart').disabled = !nodes.some(n=>saved.has(n.name));
  draw();
}
for (const k of names.slice(0,3)) button('switches',k,()=>{bits[k]^=1;draw();}).id=k;
button('switches','Step',()=>{bits.old=current; tick++; draw();}).id='step';
button('switches','Reset memory',()=>{bits.old=tick=0; draw();});
for (const [title,[x,hint]] of Object.entries(examples)) {
  if (compileAvailable(x)) button('examples',title,()=>{bits.old=tick=0;load(x,hint);choose(x[0]);});
}
function compileAvailable(x) { return !Array.isArray(x) || rules.has(x[0]) && x.slice(1).every(compileAvailable); }
$('compile').onclick = ()=>attempt(()=>load(JSON.parse($('dna').value)));
$('wire').onclick = ()=>attempt(()=>load([selected,...Array.from($('ports').children,s=>
  s.value==='tree'?tree:leaves[s.selectedIndex])]));
$('cut').onclick = ()=>{
  if (cuts.has(selected)) cuts.delete(selected); else cuts.add(selected);
  choose(selected); draw();
};
$('fold').onclick = ()=>attempt(()=>{
  const key = 'f'+(saved.size+1);
  let table = '';
  const temp = compile(tree);
  for (let i=0;i<16;i++) {
    const input = Object.fromEntries(names.map((k,j)=>[k,(i>>(3-j))&1]));
    table += evaluate(temp,input,cuts);
  }
  rules.set(key,table);
  saved.set(key,tree);
  choose(key);
  load([key,...names],'Folded all 16 rows into '+key+'. This table now runs even if you cut a rule inside it.');
});
$('openPart').onclick = ()=>attempt(()=>{
  const part = [...nodes].reverse().find(n=>saved.has(n.name));
  const copy = structuredClone([tree]);
  const slot = [0,...part.path];
  const parent = slot.slice(0,-1).reduce((p,i)=>p[i],copy);
  const args = parent[slot.at(-1)].slice(1);
  function expand(x) {
    if (Array.isArray(x)) return [x[0],...x.slice(1).map(expand)];
    return names.includes(x) ? args[names.indexOf(x)] : x;
  }
  parent[slot.at(-1)] = expand(saved.get(part.name));
  load(copy[0]);
});
canvas.onclick = e=>{
  const r = canvas.getBoundingClientRect();
  const node = nodes.find(n=>!n.rank && Math.abs(n.x-800*(e.clientX-r.left)/r.width)<45 && Math.abs(n.y-600*(e.clientY-r.top)/r.height)<27);
  if (!node) return;
  const copy = structuredClone([tree]), path = [0,...node.path];
  const parent = path.slice(0,-1).reduce((p,i)=>p[i],copy);
  parent[path.at(-1)] = leaves[(leaves.indexOf(node.name)+1)%leaves.length];
  load(copy[0]);
};
if (new URLSearchParams(location.search).has('lab')) {
  $('lab').textContent = 'Lab · Compare two wirings for the carry bit over all 16 input settings. Try cutting pick or both first.';
  const versions = [examples.Carry[0],['pick','a','b',0]];
  const result = document.createElement('output');
  for (const x of versions) button('lab', x[0],()=>{load(x);choose(x[0]);});
  button('lab','Compare',()=>{
    const plans = versions.map(compile);
    let same = 0, broken = 0;
    for (let i=0;i<16;i++) {
      const row = Object.fromEntries(names.map((k,j)=>[k,(i>>(3-j))&1]));
      const [a,b] = plans.map(plan=>evaluate(plan,row,cuts));
      if (a===null || b===null) broken++;
      else if (a===b) same++;
    }
    result.textContent = 'Last run · '+same+' of 16 equal · '+broken+' blocked';
  });
  $('lab').append(result);
}
choose('pick');
load(...examples.Remember);
})();
