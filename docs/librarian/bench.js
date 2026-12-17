// Browser replay. The discovery and canonical lowering run in Python.
'use strict';
const el = id => document.getElementById(id);
const word = n => n.toString(2).padStart(3, '0');
const histories = Array.from({length:8}, (_, i) => i);
const letters = 'ABCD';
const shelves = {
  sparse: [[8,9,10,11],[8,9,10,11], 'Only one machine stays dark. Can you find the second flash before the questions run out?'],
  repeat: [[12,13,14,11],[12,13,14,11], 'The first two questions agree in input order. Can another question tell you more?'],
  opposite: [[15,16,17,18],[15,16,17,18], 'Every light flips between 000 and 001. Can these rows tell the same machines apart?'],
  self: [[19,20,21,22],[19,20,21,22], 'Find the very link that compares two rows. The first two inputs both send 00 to the link. Then come 01, 10 and four copies of 11.'],
  hive: [[23,1,2,3],[0,1,2,3], 'Machine A reads an old message. In the lab, recover the wire that copies the latest tick.'],
  temporal: [[0,1,2,3],[0,1,2,3], 'A machine can copy a tick or compare two ticks. Find a row where exactly two light up.'],
  twins: [[0,3,4,7],[0,3,4,7], 'Two machines both report change. Which ticks does each compare?'],
  missing: [[0,1,2,3],[4], 'You need a change detector. Its exact recipe is missing from this shelf.']
};
const labels = ['Now','Previous','Oldest','Latest change','Earlier change','Both recent','Either end','Oldest reversed','Flash on 001','Flash on 010','Flash on 011','Always dark','First two','Only 010','Only 011','Only 000','Middle pair','Odd pair','Only 001','Librarian link','Flip 00 and 01','Flip 10 and 01','Flip 11 and 01','Archived wire'];
const orders = {pair:'Compare splits',tree:'Any split', bare:'Removed', invert:'Inverted', reverse:'Backwards'};

// The recorded splitSB message in agent_shelf/information/report.json.
function archive() {
  const shift={low:0,high:1,none:2}[el('port').value];
  const bits=[0,1,0,1,2,3,2,3].map(v=>(v>>shift)&1);
  let exact=0;
  for(let n=0;n<64;n++) {
    let last=0, memory=0, address=0, ok=true;
    for(let i=5;i>=0;i--) {
      const now=(n>>i)&1;
      if ((now&&!memory)!==(now&&!last)) ok=false;
      address=(2*address+now)%8;
      memory=bits[address];
      last=now;
    }
    exact+=Number(ok);
  }
  el('found').textContent=bits.join('')+' · '+exact+' of 64 streams correct.';
  return bits.join('');
}

function gene(i, macro) {
  function difference(a,b) { return macro ? ['g9',a,b] : ['pick',a,['pick',b,0,1],b]; }
  if (i>=12) {
    // Build the live machine from its eight terminal replies.
    const build=(pins,bits)=>pins.length?['pick',pins[0],
      build(pins.slice(1),bits.slice(bits.length/2)),build(pins.slice(1),bits.slice(0,bits.length/2))]:+bits;
    if (i===23) return build(['~u','~t','x'], archive());
    if (i>=19) {
      const table=[0,0,1,2,3,3,3,3].map(q=>{
        const bit=read(window.LIBRARY.link,{a:q>>1,b:q&1});
        return i===19?bit:bit^Number(q===1||q===[0,2,3][i-20]);
      });
      return build(['~u','~t','x'],table.join(''));
    }
    return build(['~u','~t','x'],['11000000','00100000','00010000','10000000','01100000','01010000','01000000'][i-12]);
  }
  if (i>=8 && i<=10) {
    return [...word(i-7)].reduceRight((tail,bit,j) =>
      ['pick',['~u','~t','x'][j], bit==='1'?tail:0, bit==='0'?tail:0],1);
  }
  return ['x','~t','~u',difference('x','~t'),difference('~t','~u'),
    ['pick','~t','x',0],['pick','~u',1,'x'],['pick','~u',0,1],0,0,0,0][i];
}
function read(t,pins) {
  if (typeof t==='number') return t;
  if (typeof t==='string') return pins[t];
  if (t[0]==='pick') return read(t[read(t[1],pins)?2:3],pins);
  if (t[0]==='g9') return +'0110'[2*read(t[1],pins)+read(t[2],pins)];
  throw Error('Unsupported word');
}
const reverse = i => parseInt([...word(i)].reverse().join(''),2);
function prediction(tree,i) {
  const [u,t,x] = [...word(i)].map(Number);
  return read(tree,{x,'~t':t,'~u':u});
}
// Independent reference for the target. No reference answer reaches the chooser.
function reference(k,i) {
  const [p,q,r] = [...word(i)].map(Number);
  if(k>=19) return +['11001111','00101111','11111111','11100000'][k-19][i];
  if(k>=12) return Number([[0,1],[2],[3],[0],[1,2],[1,3],[1]][k-12].includes(i));
  return k>=8 ? Number(k<11 && i===k-7) : [r,q,p,r^q,q^p,q&r,p|r,1-p][k];
}
function shape(t) { return Array.isArray(t)?t[0]+'('+t.slice(1).map(shape).join(', ')+')':String(t); }
function count(t) {return Array.isArray(t)?1+t.slice(1).reduce((a,b)=>a+count(b),0):0;}
let ids,targets,rows,live,path,target,sequence;
function arrange(mode) {
  if (mode==='bare') return histories.slice();
  if (mode==='reverse') return histories.slice().reverse();
  function mark(i) {
    const [a,b,c,d]=rows[i];
    return read(window.LIBRARY.tree,{a,b,c,d});
  }
  const list=histories.slice().sort((i,j)=>(mark(j)-mark(i))*(mode==='invert'?-1:1));
  if (mode==='pair' && mark(list[0])) {
    const pos=list.findIndex(i=>{
      const [a,b,c,d]=rows[i].map((v,j)=>read(window.LIBRARY.link,{a:v,b:rows[list[0]][j]}));
      return mark(i) && read(window.LIBRARY.tree,{a,b,c,d});
    });
    if(pos>1) list.splice(1,0,list.splice(pos,1)[0]);
  }
  return list;
}
function choose(list,active,log) {
  if (active.length<2 || log.length===2) return undefined;
  const left=list.filter(i=>!log.some(e=>e.i===i));
  if (active.length===3) return left[0];
  return left.find(i=>active.reduce((a,j)=>a+rows[i][j],0)===active.length/2) ?? left[0];
}
function observe(i,active,log,k) {
  const y=reference(k,i);
  log.push({i,y});
  return active.filter(j=>rows[i][j]===y);
}
const mismatch = (j,k) => histories.find(i=>rows[i][j]!==reference(k,i));
function score(mode) {
  const totals=[0,0,0,0], list=arrange(mode);
  for (const k of targets) {
    let active=ids.map((_,j)=>j), log=[], i;
    while ((i=choose(list,active,log))!==undefined) active=observe(i,active,log,k);
    totals[!active.length?3:active.length>1?2:mismatch(active[0],k)===undefined?0:1]++;
  }
  return totals;
}
function showGene() {
  const j=+el('inspect').value;
  const t=gene(ids[j],el('macro').checked);
  const dependent=shape(t).includes('~');
  el('gene').textContent=(dependent?'t = x   u = ~t\n':'')+'y = '+shape(t)+(shape(t).includes('g9')?'\ng9 = 0110 (00 to 11)':'');
  el('link').textContent=(dependent?'x is now. ~t reads one tick back and ~u reads two. Both start at zero. ':'')+
    (rows[0][j]===null?'A required delay is missing.': 'In input order 000 to 111 it gives '+rows.map(row=>row[j]).join('')+'.');
}
function loadShelf() {
  let hint;
  [ids,targets,hint]=shelves[el('shelf').value];
  el('hint').textContent=hint;
  el('target').replaceChildren(...targets.map(k=>new Option(labels[k],k)));
  if (ids[0]>=8 && ids[0]<19) el('target').value=targets[1];
  el('inspect').replaceChildren(...ids.map((k,j)=>new Option(letters[j]+' · '+labels[k],j)));
  el('archive').open=ids[0]===23;
  reset();
}
function reset() {
  archive();
  path=[];
  target=+el('target').value;
  const trees=ids.map(k=>gene(k,el('macro').checked));
  rows=histories.map(i=>trees.map(t=>{
    if (el('cut').checked && shape(t).includes('~')) return null;
    const signal=el('wire').value==='straight'?i:reverse(i);
    return prediction(t,el('wire').value==='repair'?reverse(signal):signal);
  }));
  sequence=arrange(el('order').value);
  live=ids.map((_,j)=>j).filter(j=>rows[0][j]!==null);
  el('cost').textContent='The four recipes use '+trees.reduce((s,t)=>s+count(t),0)+' gate calls before expansion. '+
    (live.length<4?'A missing recipe leaves no four-way question. Restore the delay to resume.':'The target always reads the original signal.');
  el('scores').replaceChildren();
  if (live.length===4) {
    for (const [mode,name] of Object.entries(orders)) {
      const row=el('scores').insertRow();
      for (const v of [name,...score(mode)]) row.insertCell().textContent=v;
    }
  }
  showGene();
  refresh();
}
function refresh() {
  const eligible=rows[0].every(v=>v!==null);
  const next=eligible?choose(sequence,live,path):undefined;
  const remaining=sequence.filter(i=>!path.some(e=>e.i===i));
  el('manual').replaceChildren(...remaining.map(i=>new Option(word(i),i)));
  if (next!==undefined) el('manual').value=next;
  for (const id of ['step','manual','ask']) el(id).disabled=next===undefined;
  el('step').textContent=next===undefined?'Round over':'Let Scavenger ask '+word(next);
  el('trace').textContent=path.map(({i,y})=>word(i)+' → '+y+'   ').join('')+
    (!eligible?'The delay is missing. Restore it in the lab.':
      live.length===0?'No match remains.':
      live.length===1?'Only '+letters[live[0]]+' fits so far. Test it in the lab.':
      (next===undefined?'Still tied. ':'Possible copies · ')+live.map(j=>letters[j]).join(', '));
  el('verify').disabled=live.length!==1||!eligible;
  el('result').textContent='';
  draw(next);
}
function ask(i) {
  if (el('step').disabled || path.some(e=>e.i===i)) return;
  live=observe(i,live,path,target);
  refresh();
}
function verify() {
  const i=mismatch(live[0],target);
  el('result').textContent=i===undefined?'All eight agree on this three-tick test.':
    'On '+word(i)+' the target gives '+reference(target,i)+' and '+letters[live[0]]+' gives '+rows[i][live[0]]+'.';
}

const board=el('board'), ctx=board.getContext('2d'), pen=Pyro.kit(ctx);
ctx.scale(2,2);
function beetle(x,y) {
  pen.smudge(x-2,y+5,23,10);
  for(const s of [-1,1]) {
    for(const i of [-1,0,1]) pen.leg([[x+i*6,y],[x+i*13-4,y+s*14],[x+i*17-8,y+s*18]],1.15);
    pen.thread([x+11,y+s*4],[x+31,y+s*13],{sag:-6*s,w:1.5});
    pen.ball(x+8,y+s*3,5);
  }
  pen.ball(x-4,y,13,{ry:9,wash:Pyro.tint('rust',.45)});
  pen.scribble(x-5,y,8,{n:19});
  pen.nervous([[x-17,y],[x-10,y+1],[x+4,y]]);
  pen.knot(x+10,y,3);
}
let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(next) {
  repaintDraw = () => draw(next);
  pen.ground(640,480,12);
  const title=(s,x,y,size=23)=>pen.label(s,x,y,{align:'center',size,bold:true});
  title('Try',94,41);
  title('Reply',555,41);
  for(let j=0;j<4;j++) {
    const x=213+j*74;
    title(letters[j],x,41);
    pen.thread([x,52],[x,438],{a:.42,sag:0});
  }
  pen.nervous([[31,57],[228,55],[440,58],[612,56]],{w:1.1});
  sequence.forEach((i,r)=>{
    const y=86+r*46;
    const asked=path.find(e=>e.i===i);
    if (i===next || asked) {
      ctx.fillStyle=Pyro.tint(asked?'moss':'ember',.19);
      ctx.fillRect(22,y-20,596,40);
      if (i===next) beetle(49,y);
    }
    title(word(i),113,y+8,25);
    pen.thread([155,y],[489,y],{sag:2,seed:r});
    rows[i].forEach((value,j)=>{
      const x=213+j*74;
      ctx.save();
      if(!live.includes(j)) ctx.globalAlpha=.32;
      if (value===null) title('×',x,y+8);
      else {
        pen.ball(x,y,12,{seed:i*5+j,wash:Pyro.tint(value?'rust':'ochre',value?.45:.06)});
        if (value) {
          pen.scribble(x,y,8,{n:25,seed:j+5*i});
          pen.knot(x,y,4);
        }
      }
      ctx.restore();
    });
    if (asked) title(asked.y?'lit':'dark',553,y+8);
    else if(i===next) title('next',553,y+8);
  });
  title('filled = light     ·     hollow = dark',320,462,21);
  board.setAttribute('aria-label',sequence.map(i=>word(i)+' predicts '+rows[i].map(v=>v??'missing').join(' ')).join('. '));
}
board.onclick=e=>{
  const box=board.getBoundingClientRect();
  const r=Math.round(((e.clientY-box.top)*480/box.height-86)/46);
  if(r>=0 && r<8) ask(sequence[r]);
};
el('step').onclick=()=>ask(choose(sequence,live,path));
el('ask').onclick=()=>ask(+el('manual').value);
el('reset').onclick=reset;
el('shelf').onchange=loadShelf;
el('inspect').onchange=showGene;
for(const id of ['target','wire','order','cut','macro','port']) el(id).onchange=reset;
el('verify').onclick=verify;
el('tree').textContent='prefer = '+shape(window.LIBRARY.tree)+'\nlink = '+shape(window.LIBRARY.link);
loadShelf();
