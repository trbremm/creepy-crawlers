'use strict';
(async () => {
  const panel = document.getElementById('gravity-replay');
  if (!panel) return;
  const status = panel.querySelector('output');
  try {
    const response = await fetch('gravity_expectation_replay.json');
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const rows = await response.json();
    const pose = panel.querySelector('#gravity-pose');
    const condition = panel.querySelector('#gravity-condition');
    function render() {
      const row = rows.find(r => r.index === Number(pose.value) && r.condition === condition.value);
      const residual = row.sensed.map((value, i) => value - row.pred[i]);
      panel.querySelector('#gravity-pose-value').textContent = String(Number(pose.value) + 1);
      panel.querySelector('#gravity-values').innerHTML = row.sensed.map((value, i) =>
        `<tr><th scope="row">${i ? 'Left' : 'Right'} hip</th><td>${row.pred[i].toFixed(2)}</td><td>${value.toFixed(2)}</td><td>${residual[i].toFixed(2)}</td></tr>`).join('');
      status.textContent = `Body pitch ${(row.pitch * 180 / Math.PI).toFixed(0)}°, hip angles ${(row.angles[0] * 180 / Math.PI).toFixed(0)}° / ${(row.angles[1] * 180 / Math.PI).toFixed(0)}° (right / left). Contacts: ${row.contacts}.`;
    }
    pose.addEventListener('input', render); condition.addEventListener('change', render); render();
  } catch (error) { status.textContent = `The recorded fixtures could not be loaded: ${error.message}`; }
})();
