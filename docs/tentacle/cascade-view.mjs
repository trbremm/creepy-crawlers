const sceneControl = document.getElementById('cascade-scene')
const layoutControl = document.getElementById('cascade-layout')
const tick = document.getElementById('cascade-tick')
const play = document.getElementById('cascade-play')
const nextPulse = document.getElementById('cascade-next')
const reading = document.getElementById('cascade-reading')
const events = document.getElementById('cascade-events')
const canvas = document.getElementById('cascade-plot')
const ctx = canvas.getContext('2d')

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(frames, limit, peak, age) {
  repaintDraw = () => draw(frames, limit, peak, age);
  const box = {left: 52, right: 690, top: 43, bottom: 161}
  const x = t => box.left + t * (box.right - box.left) / (frames.length - 1)
  const y = force => box.bottom - force * (box.bottom - box.top) / peak
  function line(color, points, width = 1) {
    ctx.strokeStyle = color
    ctx.lineWidth = width
    ctx.beginPath()
    points.forEach(([px, py], i) => i ? ctx.lineTo(px, py) : ctx.moveTo(px, py))
    ctx.stroke()
  }
  ctx.fillStyle = '#f5ead6'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.font = '15px system-ui'
  ctx.fillStyle = '#342317'
  ctx.fillText('Force (simulation units)', 52, 24)
  ctx.fillText('Recruitment', 52, 207)
  ctx.fillText(String(Math.round(peak)), 5, box.top + 5)
  ctx.fillText('0', 30, box.bottom + 5)
  ctx.setLineDash([4, 4])
  line('#6c4938', [[box.left, y(limit)], [box.right, y(limit)]])
  ctx.setLineDash([])
  for (const [field, color, label, left] of [
    ['pair', '#9b3920', 'Arm contact', 340],
    ['object', '#186975', 'Object touch', 495],
  ]) {
    ctx.fillStyle = color
    ctx.fillText(label, left, 24)
    line(color, frames.map((frame, i) => [x(i), y(frame[field])]), 2)
  }
  frames.forEach((frame, i) => {
    if (frame.events.some(event => event.received)) line('#563672', [[x(i), 177], [x(i), 188]], 2)
  })
  line('#342317', [[x(age), box.top], [x(age), 193]])
}

try {
  const response = await fetch(new URL('./cascade-replay.json', import.meta.url))
  if (!response.ok) throw new Error(`Replay request returned ${response.status}`)
  const recordings = await response.json()
  for (const [i, recording] of recordings.entries()) {
    sceneControl.add(new Option(`Seed ${recording.seed}, body tick ${recording.scene.start}`, String(i)))
  }

  let timer = null
  const scene = () => recordings[Number(sceneControl.value)]
  const layout = () => scene().layouts[layoutControl.value]
  const hasPulse = frame => frame.events.some(event => event.received)

  function update() {
    const {scene: observed, layouts} = scene()
    const {frames, scores} = layout()
    const age = Number(tick.value)
    const frame = frames[age]
    const clear = frame.pair < scores.limit ? 'Below relief threshold' : 'Contact load present'
    reading.textContent = `Tick ${age + 1}. ${clear}. Pair force ${frame.pair.toFixed(1)}. Object force on arm ${observed.objectArm + 1} is ${frame.object.toFixed(1)}.`
    events.replaceChildren()
    const pulses = frame.events.filter(e => e.received)
    for (const pulse of pulses) {
      const row = document.createElement('li')
      const origin = Math.floor(pulse.root / 16) + 1
      const end = Math.floor(pulse.site / 16) + 1
      row.textContent = `Arm ${origin} to arm ${end}, joint ${pulse.site % 16 + 1}, hop ${pulse.hop}`
      events.append(row)
    }
    if (!pulses.length) {
      const row = document.createElement('li')
      row.textContent = 'No recruited pulse this tick.'
      events.append(row)
    }
    nextPulse.disabled = !frames.some(hasPulse)
    const peak = Math.max(...Object.values(layouts).flatMap(({frames, scores}) =>
      [scores.limit, ...frames.flatMap(frame => [frame.pair, frame.object])]))
    draw(frames, scores.limit, peak, age)
  }

  function pause() {
    clearInterval(timer)
    timer = null
    play.textContent = 'Play'
  }
  play.addEventListener('click', () => {
    if (timer !== null) {
      pause()
      return
    }
    if (tick.value === tick.max) tick.value = 0
    play.textContent = 'Pause'
    timer = setInterval(() => {
      tick.value = Number(tick.value) + 1
      update()
      if (tick.value === tick.max) pause()
    }, 75)
  })
  nextPulse.addEventListener('click', () => {
    pause()
    const {frames} = layout()
    const next = frames.findIndex((frame, i) => i > Number(tick.value) && hasPulse(frame))
    tick.value = next >= 0 ? next : frames.findIndex(hasPulse)
    update()
  })
  for (const input of [sceneControl, layoutControl, tick]) input.addEventListener('input', () => {
    pause()
    update()
  })
  play.disabled = false
  update()
} catch (error) {
  reading.textContent = 'The recorded cascade could not load.'
  console.error(error)
}
