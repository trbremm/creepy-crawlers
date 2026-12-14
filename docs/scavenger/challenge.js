(() => {
  const box = document.querySelector('#challenge')
  const word = box.querySelector('input')
  const width = box.querySelector('select')
  const result = box.querySelector('output')
  const suspects = ['quiet', 4, 5, 6]
  function reply(source, bits) {
    if (source === 'quiet') return '0'.repeat(bits.length)
    if (typeof source === 'number') return ('0'.repeat(source) + bits).slice(0, bits.length)
    return Array.from(bits, (_, i) => bits.slice(0, i + 1).endsWith(source) ? '1' : '0').join('')
  }
  function diagnose(source) {
    let fits = suspects
    for (const probe of ['110000', '1000000']) {
      const actual = reply(source, probe)
      fits = fits.filter(k => reply(k, probe) === actual)
      if (fits.length < 2) break
    }
    return fits.length === 1 ? fits[0] : null
  }
  function run() {
    const n = Number(width.value)
    const bits = word.value.trim()
    if (!/^[01]{1,64}$/.test(bits)) {
      box.querySelector('pre').textContent = ''
      box.querySelector('samp').textContent = ''
      result.textContent = 'Enter 1 to 64 bits, using only 0 and 1.'
      return
    }
    const caught = [], missed = []
    for (let i = 0; i < 2 ** n; i++) {
      const trigger = i.toString(2).padStart(n, '0')
      const guess = diagnose(trigger)
      if (guess === null) continue
      const hit = reply(trigger, bits) !== reply(guess, bits)
      if (hit) caught.push(trigger)
      else missed.push(trigger)
    }
    const kept = suspects.filter(k => reply(k, bits) === reply(diagnose(k), bits)).length
    result.textContent = bits.length + ' ticks · ' + caught.length + ' of ' +
      (caught.length + missed.length) + ' false guesses exposed · ' + kept + ' of 4 true guesses kept.'
    const witness = missed[0] || caught[0]
    const guess = diagnose(witness)
    box.querySelector('pre').textContent = 'Trigger ' + witness + ' looked like ' +
      (guess === 'quiet' ? 'silence' : 'delay ' + guess) + '.\nExpected  ' + reply(guess, bits) +
      '\nObserved  ' + reply(witness, bits) + '\n' + (missed.length ? 'Still fits.' : 'Caught.')
    box.querySelector('samp').textContent = caught.join(' ') || 'None'
  }
  for (const button of box.querySelectorAll('button')) {
    button.onclick = () => { word.value = button.dataset.bits; run() }
  }
  word.oninput = width.onchange = run
  box.open = location.hash === '#challenge'
  run()
})()
