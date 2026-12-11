const choice = document.getElementById('funnel-stream')
const tick = document.getElementById('funnel-tick')
const status = document.getElementById('funnel-status')
const table = document.getElementById('funnel-results')
const labels = {direct: 'Direct', delay: 'Fixed delay', leaky: 'Leaky'}

try {
  const response = await fetch(new URL('./leaky-funnel-replay.json', import.meta.url))
  if (!response.ok) throw new Error(`Replay request returned ${response.status}`)
  const scenes = await response.json()

  function update(reset = false) {
    const {stream, runs} = scenes[choice.value]
    tick.max = runs.direct.drained.tick
    if (reset) tick.value = stream.cutoff - 1
    const t = Number(tick.value)
    const arrived = stream.arrivals.filter(time => time <= t).length
    status.textContent = `Tick ${t}. Arrived ${arrived}/${stream.arrivals.length}. Live-flow cutoff at tick ${stream.cutoff - 1}.`
    table.replaceChildren()
    for (const [policy, run] of Object.entries(runs)) {
      const completed = run.exits.filter(exit => exit.tick <= t)
      const wrong = completed.filter(({id, band}) => {
        const value = stream.values[id]
        const expected = Number(value >= 0.5) + Number(run.stages.length === 2 && value >= 0.5625)
        return expected !== band
      }).length
      const held = run.stages[0].find(event => event.entry <= t && (event.exit ?? Infinity) > t)
      const tr = table.insertRow()
      tr.dataset.policy = policy
      const heading = document.createElement('th')
      heading.scope = 'row'
      heading.textContent = labels[policy]
      tr.append(heading)
      for (const value of [completed.length - wrong, wrong, arrived - completed.length,
                           held ? `#${held.id} (${stream.values[held.id]})` : 'Empty']) {
        tr.insertCell().textContent = String(value)
      }
    }
  }

  choice.addEventListener('input', () => update(true))
  tick.addEventListener('input', () => update())
  update(true)
} catch (error) {
  status.textContent = 'The recorded stream could not load.'
  console.error(error)
}
