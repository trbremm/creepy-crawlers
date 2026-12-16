'use strict';
(async () => {
  const root = document.querySelector('#bolt-evidence');
  if (!root) return;
  const choice = root.querySelector('select'), tick = root.querySelector('input'), out = root.querySelector('output');
  try {
    const response = await fetch('results/bolt_effort_replay_20261211.json');
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const rows = await response.json();
    function render() {
      const row = rows.find(r => r.name === choice.value);
      if (!row) throw new Error('Recording unavailable');
      tick.max = String(row.field.length - 1);
      tick.value = String(Math.min(Number(tick.value), Number(tick.max)));
      const i = Number(tick.value);
      const packet = row.fresh[i] ? (row.high[i] ? 'fresh high disagreement' : 'fresh quiet sample') : 'repeated packet';
      out.textContent = `Tick ${i} · ${packet} · field ${row.field[i].toFixed(3)} · exact charge ${row.charge[i].toFixed(0)} of 3 · exact event ${row.held[i] ? 'held' : 'off'}`;
    }
    choice.addEventListener('change', () => { tick.value = '0'; render(); });
    tick.addEventListener('input', render);
    render();
  } catch (error) { out.textContent = `Could not load the replay: ${error.message}`; }
})();
