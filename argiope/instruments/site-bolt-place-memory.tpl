<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@@AG:fields:title@@</title>
<link rel="icon" type="image/png" sizes="192x192" href="icon.png">
  <link rel="stylesheet" href="../style/pyro.css">
  <style>
    body { background: var(--bg, #f5edde); color: var(--ink, #33271f); }
    main { max-width: 720px; margin: 2rem auto; padding: 0 1rem; }
    a { color: var(--acc, #843913); }
    .controls { display: flex; flex-wrap: wrap; align-items: end; gap: .75rem; }
    label { display: grid; gap: .25rem; }
    button, select { font: inherit; }
    canvas { display: block; width: 100%; height: auto; margin: 1rem 0; border: 1px solid currentColor; }
    table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
    th, td { padding: .3rem .5rem; border-bottom: 1px solid currentColor; text-align: left; }
  </style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
  <nav><a href="index.html">BOLT twin</a> · <a href="../memory/">Memory experiments</a></nav>
  <h1>@@AG:fields:h1@@</h1>
  <p>@@AG:fields:p@@</p>
  <div class="controls">
    <label>@@AG:fields:label@@ <select id="patch"></select></label>
    <label>@@AG:fields:label-2@@
      <select id="mode">
        <option value="recent">@@AG:fields:option@@</option>
        <option value="all">@@AG:fields:option-2@@</option>
        <option value="none">@@AG:fields:option-3@@</option>
        <option value="swap">@@AG:fields:option-4@@</option>
      </select>
    </label>
    <button id="visit" type="button">@@AG:fields:button@@</button>
    <button id="change" type="button">@@AG:fields:button-2@@</button>
  </div>
  <canvas id="map" width="680" height="300" role="img" aria-label="Six rolling lanes with a forecast marker and the most recent measured path"></canvas>
  <p id="status" role="status">@@AG:fields:p-2@@</p>
  <p>@@AG:fields:p-3@@</p>
  <table>
    <caption>Observed travel in the 0.32 s after the request point</caption>
    <thead><tr><th scope="col">Patch</th><th scope="col">Visits</th><th scope="col">Recent</th><th scope="col">All visits</th></tr></thead>
    <tbody id="register"></tbody>
  </table>
</main>
<script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script>
<script src="../style/effortcell.js"></script>
<script src="twin.js"></script>
<script src="place-memory.js"></script>
<script>
  const { PlaceRegister, visitPlace, layouts, laneCount, entrance } = BoltPlaceMemory;
  const { arena } = BoltTwin;
  const memory = new PlaceRegister();
  const floor = layouts[0].slice();
  const names = ['A', 'B', 'C', 'D', 'E', 'F'];
  const patch = document.getElementById('patch');
  const mode = document.getElementById('mode');
  const status = document.getElementById('status');
  const body = document.getElementById('register');
  const canvas = document.getElementById('map');
  const ink = canvas.getContext('2d');
  let visits = 0, last;

  for (const [i, name] of names.entries()) patch.add(new Option(name, String(i)));
  patch.value = '1';
  const cm = value => (100 * value).toFixed(1) + ' cm';
  const x = value => value / arena.width * canvas.width;
  const y = value => value / arena.height * canvas.height;

  function draw() {
    const height = canvas.height / laneCount;
    for (let lane = 0; lane < laneCount; lane++) {
      ink.fillStyle = '#ece0ca';
      ink.fillRect(0, lane * height, canvas.width, height);
      ink.fillStyle = floor[lane] === 'slick' ? '#bfcfd0' : '#ddc6a4';
      ink.fillRect(x(entrance), lane * height, canvas.width - x(entrance), height);
      ink.strokeStyle = '#927c60';
      ink.strokeRect(0, lane * height, canvas.width, height);
      ink.fillStyle = '#3d2c20';
      ink.font = '17px sans-serif';
      ink.fillText(names[lane], 12, (lane + 0.58) * height);
    }
    if (!last) return;
    ink.beginPath();
    ink.moveTo(x(last.origin[0]), y(last.origin[1]));
    for (const point of last.path) ink.lineTo(x(point[0]), y(point[1]));
    ink.strokeStyle = '#246475';
    ink.lineWidth = 2;
    ink.stroke();
    const end = last.path.at(-1);
    ink.beginPath();
    ink.arc(x(end[0]), y(end[1]), 5, 0, Math.PI * 2);
    ink.fillStyle = '#246475';
    ink.fill();
    ink.beginPath();
    ink.arc(x(last.origin[0] + last.predicted), y(last.origin[1]), 9, 0, Math.PI * 2);
    ink.strokeStyle = '#985022';
    ink.stroke();
    ink.beginPath();
    ink.arc(x(last.origin[0] + last.revised.weak), y(last.origin[1]), 12, 0, Math.PI * 2);
    ink.strokeStyle = '#376347';
    ink.stroke();
  }

  function showFacts() {
    body.replaceChildren(...names.map((name, key) => {
      const readout = memory.read(key);
      const row = document.createElement('tr');
      const cells = [name, readout?.count ?? 0, readout ? cm(readout.recentMean) : '—', readout ? cm(readout.mean) : '—'];
      cells.forEach(value => {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.append(cell);
      });
      return row;
    }));
  }

  document.getElementById('visit').addEventListener('click', () => {
    const lane = Number(patch.value);
    last = visitPlace(memory, { lane, floor: floor[lane], visit: ++visits, mode: mode.value });
    const request = last.asked === null ? 'No request.' : last.found
      ? 'Asked patch ' + names[last.asked] + ' and received ' + last.found.count + ' prior visits.'
      : 'Asked patch ' + names[last.asked] + ' and found no prior visits.';
    status.textContent = request + ' First forecast ' + cm(last.predicted) + '. After sensing ' +
      cm(last.revised.weak) + '. Moved ' + cm(last.actual) + '.';
    showFacts();
    draw();
  });
  document.getElementById('change').addEventListener('click', () => {
    const lane = Number(patch.value);
    floor[lane] = floor[lane] === 'slick' ? 'nominal' : 'slick';
    last = null;
    status.textContent = 'Patch ' + names[lane] + ' now has ' + (floor[lane] === 'slick' ? 'low' : 'normal') + ' grip. No new visit has been recorded.';
    draw();
  });
  showFacts();
  draw();
</script>
</body>
</html>
