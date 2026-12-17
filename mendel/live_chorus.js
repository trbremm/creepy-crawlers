// Live input and measurement adapter. volume() above is the project's Chorus solver.
function chorusGame({board, centre, genome}) {
  const {arm, threshold, window: duration} = genome;
  const {n, xyz, card} = board;
  const fresh = () => volume(board, arm, centre, card.spread, board.homeo_rates[arm] || 0);
  const field = fresh();
  const points = Array.from({length: n}, (_, i) => [
    66 + xyz[3*i] * 692 + xyz[3*i+2] * 76,
    97 + xyz[3*i+1] * 322 + (1 - xyz[3*i+2]) * 44
  ]);
  const distance = (i, x, y) => Math.hypot(points[i][0] - x, points[i][1] - y);
  const target = points.reduce((best, _, i) =>
    distance(i, 450, 280) < distance(best, 450, 280) ? i : best, 0);
  const noise = new Float64Array(n), change = new Float64Array(n);
  let seed = card.seed >>> 0;
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return (seed + .5) / 4294967296;
  }
  let twin = null, pulse = null;
  const game = {field, points, target, change, age: 0, peak: 0, wins: 0, tries: 0, hit: false};
  function tap(x, y, power) {
    if (distance(target, x, y) < 115) return false;
    const drive = points.map((_, i) => power * Math.max(0, 1 - distance(i, x, y) / 62));
    if (!drive.some(v => v > 0)) return false;
    // Clone the current material, including evolving local gains and input history.
    twin = fresh();
    for (const key of ['x', 'y', 'logg', 'g', 'hist']) twin[key] = field[key].slice();
    twin.t = field.t;
    pulse = drive;
    change.fill(0);
    Object.assign(game, {age: 0, peak: 0, hit: false, tapAt: [x, y], tries: game.tries + 1});
    return true;
  }
  function step(loud) {
    const bit = random() < .5 ? -1 : 1;
    for (let i = 0; i < n; i++)
      noise[i] = card.noise * Math.sqrt(-2 * Math.log(random())) * Math.cos(2 * Math.PI * random());
    const level = loud ? LOUD : QUIET;
    field.step(bit, level, i => noise[i] + (pulse ? pulse[i] : 0));
    pulse = null;
    if (!twin) return;
    twin.step(bit, level, i => noise[i]);
    for (let i = 0; i < n; i++) change[i] = Math.abs(field.x[i] - twin.x[i]);
    game.age++;
    game.peak = Math.max(game.peak, change[target]);
    if (!game.hit && game.peak >= threshold) {
      game.hit = true;
      game.wins++;
    }
    if (game.age === duration) twin = null;
  }
  return Object.assign(game, {tap, step});
}

window.mountToy = ({canvas, pen, data, result}) => {
  const controls = document.getElementById('controls');
  const bar = document.createElement('div');
  bar.className = 'cc-row';
  bar.innerHTML = '<button class="cc-btn primary" id="pulse">Tap left</button>' +
    '<button class="cc-btn" id="pause">Pause</button>' +
    '<button class="cc-btn" id="step">Step</button>' +
    '<button class="cc-btn" id="restart">Restart</button>';
  controls.before(bar);
  const button = id => bar.querySelector('#' + id);
  const switcher = document.createElement('button');
  switcher.className = 'cc-btn';
  const save = document.createElement('a');
  save.download = 'toy.genome.json';
  save.textContent = 'Save toy genome';
  const actions = document.createElement('div');
  actions.className = 'cc-row';
  actions.append(switcher, save);
  controls.after(actions);
  const kits = {pen: DaVinci.style(pen, 'pen'), facets: DaVinci.style(pen, 'facets')};
  let style = data.genome.style, game = chorusGame(data), settings, notice = '';
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
  canvas.style.cursor = 'crosshair';
  canvas.setAttribute('aria-label', 'Tap the cloud outside the central ring, or use Tap left.');
  function updateStyle() {
    switcher.textContent = style === 'pen' ? 'Draw with facets' : 'Draw with ink';
    const genes = JSON.stringify({...data.genome, style}, null, 2) + '\n';
    save.href = 'data:application/json;charset=utf-8,' + encodeURIComponent(genes);
  }
  updateStyle();
  function render() {
    const P = kits[style];
    const {field, points, change, hit, peak, age, tries, wins, target} = game;
    const [tx, ty] = points[target];
    const label = (s, x, y, size, align = 'left') => P.label(s, x, y, {size, align});
    P.ground(canvas.width, canvas.height);
    label('Lanterns   ' + wins + ' / ' + tries, 38, 48, 30);
    label('Tick ' + field.t, 860, 48, 24, 'right');
    const status = notice || (!tries ? 'Tap outside the ring' :
      hit ? 'Lantern lit!' : age === data.genome.window ? 'Faded · try again' : 'Pulse   ' + age + ' / ' + data.genome.window);
    label(status, 450, 48, 29, 'center');
    P.line([[35, 67], [865, 67]], {w: 1});
    const live = age < data.genome.window;
    const strength = i => live ? Math.min(1, Math.sqrt(change[i] * 4)) : 0;
    // Each short thread follows a real incoming link. The board owns the full graph.
    for (let i = 0; i < points.length; i++) {
      const v = strength(i);
      if (i % 5 === 0 || v > .3) {
        const j = data.board.idx[i * data.board.k];
        P.line([points[i], points[j]], {w: .5 + v * 2, a: .22 + .6 * v});
      }
    }
    for (let i = 0; i < points.length; i++) {
      const [x,y] = points[i], v = strength(i);
      const size = 1 + 1.8 * Math.abs(field.x[i]);
      if ((i % 4 === 0 && v > .09) || i % 17 === 0) P.ball(x,y, size + 7*v + 1);
      else P.knot(x,y, size + 2.8*v, .65);
    }
    if (game.tapAt && age < 9) P.circle(...game.tapAt, 12 + age * 6, {w: 2});
    P.circle(tx, ty, 115, {w: 2, a: .85});
    P.circle(tx, ty, 111, {w: 1, a: .45});
    if (hit) {
      for (let i = 0; i < 16; i++) {
        const a = i * Math.PI / 8;
        P.line([35, 67 + 8 * (i % 2)].map(r => [tx+r*Math.cos(a), ty+r*Math.sin(a)]), {w: 3});
      }
    }
    // A lantern with a loop, cap, glass and foot at the measured point.
    P.circle(tx, ty - 29, 8, {w: 2});
    P.line([[tx-22,ty-15], [tx,ty-27], [tx+22,ty-15]], {w: 4});
    P.ball(tx, ty+2, 18, {ry: 20});
    if (hit) {
      P.wash(g => g.arc(tx,ty,33,0,Math.PI*2), 'ochre', .55);
      P.knot(tx, ty, 10);
    }
    for (const y of [-16,21]) P.line([[tx-22,ty+y],[tx+22,ty+y]], {w: 5});
    label('Peak', 38, 512, 24);
    P.line([[115, 505], [772, 505]], {w: 1});
    const end = 115 + Math.min(1, peak/data.genome.threshold) * 657;
    if (end > 116) P.line([[115, 505], [end, 505]], {w: 6});
    P.ball(end, 505, 7);
    label(String(data.genome.threshold), 855, 512, 24, 'right');
    const count = tries === 1 ? ' tap' : ' taps';
    const summary = status + ' · Peak change ' + peak.toFixed(4) + ' · ' + wins + ' lit in ' + tries + count;
    if (result.value !== summary) result.value = summary;
    button('pause').textContent = paused ? 'Resume' : 'Pause';
  }
  function tick() {
    game.step(settings.world);
    render();
  }
  function tap(x, y) {
    if (game.tap(x, y, settings.power)) {
      notice = '';
      tick();
    } else {
      notice = 'Aim farther out';
      render();
    }
  }
  canvas.addEventListener('click', event => {
    const box = canvas.getBoundingClientRect();
    tap((event.clientX-box.left)*canvas.width/box.width, (event.clientY-box.top)*canvas.height/box.height);
  });
  button('pulse').onclick = () => {
    const [x,y] = game.points[game.target];
    tap(x - 126, y);
  };
  button('pause').onclick = () => { paused = !paused; render(); };
  button('step').onclick = () => { paused = true; tick(); };
  button('restart').onclick = () => {
    game = chorusGame(data);
    notice = '';
    render();
  };
  switcher.onclick = () => { style = style === 'pen' ? 'facets' : 'pen'; updateStyle(); render(); };
  globalThis.addEventListener('davinci-redraw', render);
  setInterval(() => { if (!paused && !document.hidden) tick(); }, 85);
  return values => { settings = values; render(); };
};
