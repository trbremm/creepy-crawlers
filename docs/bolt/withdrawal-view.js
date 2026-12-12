'use strict';
(async () => {
  const replay = document.querySelector('#withdrawal-replay');
  const choice = replay.querySelector('select');
  const time = replay.querySelector('input');
  const status = replay.querySelector('output');
  const rows = replay.querySelectorAll('tbody tr');

  try {
    const response = await fetch('withdrawal-replay.json');
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const { tickMs, cases } = await response.json();
    for (const { floor, power } of cases) {
      choice.add(new Option(`${floor === 'nominal' ? 'Normal' : 'Slippery'}, drive ${power}`));
    }

    function render() {
      const { firstTick, traces } = cases[choice.selectedIndex];
      const tick = Number(time.value);
      const afterCue = (firstTick + tick) * tickMs;
      status.textContent = afterCue === 0 ? 'First strong cue' : `${Math.abs(afterCue)} ms ${afterCue < 0 ? 'before' : 'after'} the first strong cue`;
      traces.forEach((trace, arm) => {
        const [urge, drive, clearance] = trace[tick];
        const cells = rows[arm].cells;
        cells[1].textContent = urge.toFixed(2);
        cells[2].textContent = drive === 0 ? 'Zero' : `${drive < 0 ? 'Reverse' : 'Forward'} ${Math.abs(drive)}`;
        cells[3].textContent = `${clearance} mm`;
      });
    }

    function select() {
      const { firstTick, traces } = cases[choice.selectedIndex];
      time.max = traces[0].length - 1;
      time.value = -firstTick;
      render();
    }

    choice.addEventListener('change', select);
    time.addEventListener('input', render);
    choice.disabled = false;
    time.disabled = false;
    select();
  } catch (error) {
    status.textContent = `Could not load the withdrawal recordings (${error.message}).`;
  }
})();
