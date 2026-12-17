// Synchronous torus. Every cell gets its own fresh volume run on each turn.
(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const seed = Number(el('garden').dataset.seed);
  const brain = HighBrain.create(seed, {...HighFreeze[seed], weights:SwapReader});
  const cv = el('garden-board'), ctx = cv.getContext('2d'), pen = Pyro.kit(ctx);
  const N = 17, mid = 8, pitch = 40, left = 32, top = 60;
  const index = (x,y) => ((y+N)%N)*N + ((x+N)%N);
  let board, generation, timer, start, x, y;
  const bits = new Array(9);
  function patch(col,row) {
    let i = 0;
    for (let dy=-1; dy<=1; dy++)
      for (let dx=-1; dx<=1; dx++) bits[i++] = board[index(col+dx,row+dy)];
    return bits;
  }

  function tick() {
    const next = new Uint8Array(N*N);
    for (let row=0; row<N; row++)
      for (let col=0; col<N; col++) next[index(col,row)] = brain.predict(patch(col,row));
    board = next;
    generation++;
    draw();
  }
  function pause() {
    clearInterval(timer);
    timer = null;
    el('run').textContent = 'Play';
  }
  function play() {
    timer = setInterval(tick, 1000/Number(el('pace').value));
    el('run').textContent = 'Pause';
  }
  function reset() {
    pause();
    x = y = mid;
    generation = 0;
    board = start.slice();
    draw();
  }
  function prepare() {
    start = new Uint8Array(N*N);
    const mode = el('start').value;
    if (mode === 'soup') {
      for (let i=0; i<start.length; i++) start[i] = Number(Math.random() < .32);
    } else {
      const pattern = {six:['111','000','111'],copy:['00111','01001','10001','10010','11100'],blank:['0']}[mode];
      const origin = mid - (pattern.length >> 1);
      pattern.forEach((row,j) => [...row].forEach((v,i) => { start[index(i+origin,j+origin)] = Number(v); }));
    }
    reset();
  }
  function label(text,a,b,size=24) {
    ctx.fillStyle = Pyro.ink(.92);
    ctx.font = 'bold ' + size + 'px Georgia, serif';
    ctx.fillText(text,a,b);
  }
  function draw() {
    pen.ground(cv.width,cv.height,61);
    const signals = brain.trace(patch(x,y));
    const turn = Number(el('instant').value);
    const count = board.reduce((a,b) => a+b,0);
    const now = board[index(x,y)], next = Number(signals.score>0);
    el('number').textContent = turn;
    el('generation').textContent = generation;
    el('living').textContent = count;
    el('reading').textContent = 'Marked cell ('+(x+1)+', '+(y+1)+') is '+(now?'alive':'empty')+
      '. Next step it will '+(next ? now?'stay alive':'come alive' : now?'die':'stay empty')+'.';
    label('HighLife   /   '+generation, left,39,28);
    label('Brain pulses',754,39,28);
    for (let i=0;i<=N;i++) {
      const a=left+pitch*i, b=top+pitch*i;
      pen.thread([a,top],[a,top+pitch*N],{sag:1,a:.36,w:1.6});
      pen.thread([left,b],[left+pitch*N,b],{sag:1,a:.36,w:1.6});
    }
    for (let j=0;j<N;j++) for (let i=0;i<N;i++) {
      const k=index(i,j), a=left+(i+.5)*pitch, b=top+(j+.5)*pitch;
      if (Math.min(Math.abs(i-x),N-Math.abs(i-x))<=1 && Math.min(Math.abs(j-y),N-Math.abs(j-y))<=1) {
        ctx.fillStyle=Pyro.tint('ochre',.34);
        ctx.fillRect(a-20,b-20,40,40);
      }
      if (board[k]) {
        pen.ball(a,b,15,{wash:Pyro.tint('rust',.8),w:2,seed:k,n:15});
        pen.knot(a,b,7);
      }
    }
    pen.circle(left+(x+.5)*pitch,top+(y+.5)*pitch,19,{w:4,a:1});
    const rows = brain.nodes.length, dy = pitch*N/rows;
    const gain = Math.max(.001,...Array.from(signals.history,Math.abs));
    ctx.fillStyle = Pyro.tint('ochre',.36);
    ctx.fillRect(754+(turn-1)*23,top,23,pitch*N);
    for(let i=0;i<rows;i++) {
      const b=top+(i+.5)*dy;
      for(let t=0;t<12;t++) {
        const a=765+t*23, value=signals.history[t*rows+i];
        const strength=Math.sqrt(Math.abs(value)/gain);
        ctx.fillStyle=Pyro.tint(value<0?'ash':'ember',.13+.85*strength);
        ctx.beginPath(); ctx.arc(a,b,2+7*strength,0,Math.PI*2); ctx.fill();
        if(t===turn-1) pen.circle(a,b,9,{w:1,a:.6});
      }
    }
    label('Tap to flip a cell',left,783);
    label('Pulse '+turn+' of 12',754,783);
  }
  cv.tabIndex=0;
  cv.setAttribute('aria-label','HighLife board. Arrow keys move the ring. Space flips a cell.');
  cv.addEventListener('click', event => {
    const box=cv.getBoundingClientRect();
    const i=Math.floor(((event.clientX-box.left)*cv.width/box.width-left)/pitch);
    const j=Math.floor(((event.clientY-box.top)*cv.height/box.height-top)/pitch);
    if(i<0 || j<0 || i>=N || j>=N) return;
    pause();
    board[index(i,j)] ^= 1;
    draw();
  });
  cv.addEventListener('keydown', event => {
    const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1],' ':[0,0]}[event.key];
    if(!delta) return;
    event.preventDefault();
    pause();
    x=(x+delta[0]+N)%N;
    y=(y+delta[1]+N)%N;
    if(event.key===' ') board[index(x,y)] ^= 1;
    draw();
  });
  el('start').onchange=prepare;
  el('again').onclick=reset;
  el('step').onclick=() => { pause(); tick(); };
  el('run').onclick=() => timer ? pause() : play();
  el('pace').oninput=() => {
    el('rate').textContent=el('pace').value;
    if(timer) { pause(); play(); }
  };
  el('instant').oninput=draw;
  prepare();
})();
