const fixture = document.getElementById('t-fixture')
const tick = document.getElementById('t-tick')
const inputs = document.getElementById('t-inputs')
const arms = ['direct', 'leaky', 'delay', 'no_presence']

try {
  const response = await fetch(new URL('./t-equality-replay.json', import.meta.url))
  if (!response.ok) throw new Error(`Replay request returned ${response.status}`)
  const {threshold, replay} = await response.json()

  function update() {
    const {case: trial, traces} = replay[fixture.value]
    tick.max = traces.direct.length
    const t = Number(tick.value)
    const shown = trial.after.map((value, arm) => {
      const late = arm === Number(trial.delay > 0) && t <= Math.abs(trial.delay)
      return trial.after_present[arm] && !late ? value : 'absent'
    })
    inputs.textContent = `Tick ${t}. Input A ${shown[0]}, input B ${shown[1]}. Port active above ${threshold}.`
    for (const arm of arms) {
      const level = traces[arm][t - 1]
      document.getElementById(`t-${arm}-level`).textContent = level.toFixed(3)
      document.getElementById(`t-${arm}-state`).textContent = level > threshold ? 'Active' : 'Quiet'
    }
  }

  fixture.addEventListener('input', update)
  tick.addEventListener('input', update)
  update()
} catch (error) {
  inputs.textContent = 'The recorded traces could not load.'
  console.error(error)
}
