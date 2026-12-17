const canvas = document.getElementById('tissue-plot')
const ctx = canvas.getContext('2d')
const event = document.getElementById('tissue-event')
const tick = document.getElementById('tissue-time')
const reading = document.getElementById('tissue-reading')
const names = {continuous: 'Continuous', seams: 'Insulated seams', rewired: 'Rewired seams'}

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(fixture, time) {
  repaintDraw = () => draw(fixture, time);
  const layouts = Object.entries(fixture.layouts)
  const peak = Math.max(...layouts.flatMap(([, {a, b}]) => [...a.flat(2), ...b.flat(2)].map(Math.abs)))
  ctx.fillStyle = '#f5ead6'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.font = '17px system-ui'
  ctx.fillStyle = '#342317'
  ctx.fillText('Root', 88, 30)
  ctx.fillText('Tip', 656, 30)
  layouts.forEach(([layout, {a, b}], row) => {
    const top = 72 + row * 84
    ctx.fillStyle = '#342317'
    ctx.fillText(names[layout], 88, top - 8)
    a[time].forEach((arm, i) => arm.forEach((value, k) => {
      const rust = Math.sqrt(Math.abs(value) / peak)
      const blue = Math.sqrt(Math.abs(b[time][i][k]) / peak)
      const x = 88 + k * 36
      const y = top + i * 13
      ctx.fillStyle = '#e5d5ba'
      ctx.fillRect(x, y, 34, 11)
      ctx.fillStyle = `rgba(155,57,32,${rust})`
      ctx.fillRect(x, y, 34, 5)
      ctx.fillStyle = `rgba(24,105,117,${blue})`
      ctx.fillRect(x, y + 6, 34, 5)
      if (k === 0) {
        ctx.fillStyle = '#342317'
        ctx.font = '12px system-ui'
        ctx.fillText(`Arm ${i + 1}`, 44, y + 9)
        ctx.font = '17px system-ui'
      }
    }))
  })
}

try {
  const response = await fetch(new URL('./tissue-replay.json', import.meta.url))
  if (!response.ok) throw new Error(`Replay request returned ${response.status}`)
  const recordings = await response.json()
  function update() {
    const recording = recordings[event.value]
    const time = Number(tick.value)
    const {arm_a, arm_b, tick: start} = recording.window
    reading.textContent = `Body tick ${start + time - 1}. Rust shows the response to contact on arm ${arm_a + 1}, and blue shows the object-contact response on arm ${arm_b + 1}. ${time <= 8 ? 'During the input window.' : 'After the input window.'}`
    draw(recording, time - 1)
  }
  event.addEventListener('input', update)
  tick.addEventListener('input', update)
  update()
} catch (error) {
  reading.textContent = 'The recorded contact pair could not load.'
  console.error(error)
}
