async function showPruningProbe() {
  const stage = document.getElementById('pruning-stage');
  const table = document.getElementById('pruning-table');
  const status = document.getElementById('pruning-status');
  const report = document.getElementById('pruning-report');
  const names = {
    'main-adder': 'main adder',
    'duplicate-adder': 'duplicate adder',
    'sum-split-path': 'split path to sum',
    'monitor-split-path': 'split path to monitor',
  };
  try {
    const response = await fetch(report.href);
    if (!response.ok) throw new Error('Pruning results unavailable');
    const {before, originalCircuit, rounds} = await response.json();
    const cuts = rounds.filter(round => round.accepted !== null)
      .map(round => round.candidates.find(candidate => candidate.cut === round.accepted));

    function render() {
      const applied = cuts.slice(0, Number(stage.value));
      const metrics = applied.at(-1)?.metrics ?? before;
      const remaining = originalCircuit.units.filter(unit => !applied.some(cut => cut.cut === unit.id));
      status.textContent = 'Active paths: ' + remaining.map(unit => names[unit.id]).join(', ') + '.';
      const body = table.tBodies[0];
      body.replaceChildren();
      const values = [
        ['Sum port', metrics.sumLeakedBits, metrics.sumLostBits.toFixed(3), metrics.sumRmse.toFixed(4)],
        ['Monitor', metrics.monitorLeakedBits, '—', '—'],
        ['Both ports together', metrics.jointLeakedBits, '—', '—'],
      ];
      for (const [label, leak, loss, rmse] of values) {
        const row = body.insertRow();
        const heading = document.createElement('th');
        heading.scope = 'row';
        heading.textContent = label;
        row.append(heading);
        for (const value of [leak.toFixed(3), loss, rmse]) {
          const cell = row.insertCell();
          cell.className = 'n';
          cell.textContent = value;
        }
      }
    }

    render();
    table.hidden = stage.disabled = false;
    stage.addEventListener('change', render);
  } catch {
    status.textContent = 'The interactive results could not load. The pruning report is linked below.';
  }
}

showPruningProbe();
