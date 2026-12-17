const controls = ['exam', 'case', 'arm', 'tick'].map(id => document.getElementById(`chevron-${id}`))
const reading = document.getElementById('chevron-reading')
const canvas = document.getElementById('chevron-plot')
const ctx = canvas.getContext('2d')
const colors = ['#9b3b20', '#196c72']

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(trace, threshold, tick) {
  repaintDraw = () => draw(trace, threshold, tick);
  const box = {left: 52, right: 616, top: 42, bottom: 224}
  const scale = value => Math.log1p(value / threshold)
  const max = Math.max(scale(threshold) * 2, ...trace.flat().map(scale))
  const x = t => box.left + (t - 1) * (box.right - box.left) / (trace.length - 1)
  const y = value => box.bottom - scale(value) * (box.bottom - box.top) / max
  function line(color, points, width = 1) {
    ctx.strokeStyle = color
    ctx.lineWidth = width
    ctx.beginPath()
    points.forEach(([px, py], i) => i ? ctx.lineTo(px, py) : ctx.moveTo(px, py))
    ctx.stroke()
  }
  ctx.clearRect(0, 0, canvas.width, canvas.height)
  ctx.font = '17px system-ui'
  ctx.fillStyle = '#352317'
  ctx.fillText('Port activity (log scale)', 52, 28)
  ctx.fillText('Tick 1', box.left, 253)
  ctx.fillText(`Tick ${trace.length}`, box.right - 58, 253)
  ctx.fillText('0', 28, box.bottom + 5)
  ctx.setLineDash([5, 5])
  line('#6c4938', [[box.left, y(threshold)], [box.right, y(threshold)]])
  ctx.setLineDash([])
  line('#ac9780', [[x(tick), box.top], [x(tick), box.bottom]])
  colors.forEach((color, arm) => {
    line(color, trace.map((sample, i) => [x(i + 1), y(sample[arm])]), 3)
    ctx.fillStyle = color
    ctx.fillText(arm ? 'B tip' : 'A tip', 454 + 83 * arm, 28)
    ctx.beginPath()
    ctx.arc(x(tick), y(trace[tick - 1][arm]), 5, 0, 2 * Math.PI)
    ctx.fill()
  })
}

try {
  const response = await fetch(new URL('./chevron-replay.json', import.meta.url))
  if (!response.ok) throw new Error(`Replay request returned ${response.status}`)
  const {threshold, replay} = await response.json()
  function update() {
    const [exam, fixture, arm, tickValue] = controls.map(control => control.value)
    const {inputs, prior, traces} = replay[exam][Number(fixture)]
    const tick = Number(tickValue)
    const trace = traces[arm]
    const [a, b] = trace[tick - 1]
    const state = a > threshold
      ? (b > threshold ? 'Both active' : 'A active')
      : (b > threshold ? 'B active' : 'Both quiet')
    const previous = prior ? ` Previous inputs ${prior.join(' and ')}.` : ''
    reading.textContent = `Tick ${tick}. Inputs ${inputs.join(' and ')}.${previous} ${state}. A tip ${a.toPrecision(3)}, B tip ${b.toPrecision(3)}. Activity threshold ${threshold}.`
    draw(trace, threshold, tick)
  }
  controls.forEach(control => control.addEventListener('input', update))
  update()
} catch (error) {
  reading.textContent = 'The recorded traces could not load.'
  console.error(error)
}
