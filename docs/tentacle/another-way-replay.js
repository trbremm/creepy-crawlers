'use strict';
(async () => {
  const root = document.querySelector('#another-way-replay');
  if (!root) return;
  const choice = root.querySelector('[data-case]');
  const time = root.querySelector('[data-time]');
  const reading = root.querySelector('[data-reading]');
  try {
    const response = await fetch('another-way-replay.json');
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const rows = await response.json();
    const neutral = rows.filter(row => !row.active);
    neutral.forEach((row, i) => choice.add(new Option(`Seed ${row.partSeed} · section ${row.segment} · ${row.degrees}°`, i)));
    function render() {
      const base = neutral[Number(choice.value)];
      const active = rows.find(row => row.active && row.segment === base.segment && row.degrees === base.degrees && row.partSeed === base.partSeed);
      if (!active) throw new Error('Matched recording unavailable');
      time.max = String(Math.max(base.trace.length, active.trace.length) - 1);
      const index = Math.min(Number(time.value), Number(time.max));
      time.value = String(index);
      const describe = row => {
        const sample = row.trace[index];
        if (!sample) return `ended (${row.delivered ? 'delivered' : row.slipped ? 'lost contact' : 'timed out'})`;
        return `tick ${sample.tick}, distance ${sample.distance.toFixed(3)}, urge ${sample.urge.toFixed(3)}, contact ${sample.contact ? 'yes' : 'no'}`;
      };
      reading.textContent = `Neutral: ${describe(base)}. Alternative: ${describe(active)}. Intervention ${active.trigger === null ? 'not triggered' : `at tick ${active.trigger}`}.`;
    }
    choice.addEventListener('change', () => { time.value = '0'; render(); });
    time.addEventListener('input', render);
    render();
  } catch (error) { reading.textContent = `Could not load the replay: ${error.message}`; }
})();
