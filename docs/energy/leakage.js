async function showLeakageProbe() {
  const tick = document.getElementById('leakage-tick');
  const width = document.getElementById('leakage-width');
  const table = document.getElementById('leakage-table');
  const status = document.getElementById('leakage-status');
  const report = document.getElementById('leakage-report');
  const names = {
    exact: 'Exact control', lossy: 'Drop one component', leaky: 'Add a trace of the split',
    shelf: 'Shelf adder', field: 'Field adder',
  };
  const showBits = value => value === 0 ? '0' : value < 0.001 ? '<0.001' : value.toFixed(3);

  try {
    const response = await fetch(report.href);
    if (!response.ok) throw new Error('Probe results unavailable');
    const {controls, rows} = await response.json();

    function render() {
      const selected = [...controls, ...rows].filter(row =>
        row.width === Number(width.value) && (row.tick === undefined || row.tick === Number(tick.value)));
      const body = table.tBodies[0];
      body.replaceChildren();
      for (const row of selected) {
        const tr = body.insertRow();
        const name = document.createElement('th');
        name.scope = 'row';
        name.textContent = names[row.model];
        tr.append(name);
        tr.insertCell().textContent = row.seed ?? '—';
        tr.insertCell().textContent = row.density === undefined ? '—' : row.density + '×';
        for (const value of [showBits(row.lostBits), showBits(row.leakedBits), row.rmse.toFixed(4)]) {
          const cell = tr.insertCell();
          cell.className = 'n';
          cell.textContent = value;
        }
      }
    }

    render();
    table.hidden = tick.disabled = width.disabled = false;
    tick.addEventListener('change', render);
    width.addEventListener('change', render);
  } catch {
    status.textContent = 'The interactive results could not load. The probe report is linked below.';
  }
}

showLeakageProbe();
