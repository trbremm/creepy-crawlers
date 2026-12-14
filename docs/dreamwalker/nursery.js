import {question} from './mind.js'
const $=id=>document.getElementById(id)

// Recorded reset pairs from nursery_reader/replay.json, seed 17 at age four.
const rooms = [
  {'00':-21.049,'11':21.773,'01':21.690,'10':-20.966},
  {'00':-21.524,'11':21.215,'01':-21.524,'10':21.215}
]
const observed = new Map()
function readRoom(word) {
  if (word) observed.set(word, rooms[$('room').selectedIndex][word])
  else observed.clear()
  const rows = Array.from(observed, ([pair, delta]) =>
    ({word:pair, t:2, x:Number(pair[1]), y:Number(delta > 5)}))
  const q = question('Which turn?', rows)
  const rule = q.alternatives[0]
  $('samples').textContent = Array.from(observed, ([pair, d]) =>
    pair+' → '+d.toFixed(3)+' lux').join(' · ')
  $('finding').textContent = q.next
    ? q.alternatives.length+' rules fit. Try '+q.next+'.'
    : rule+' · Brightening follows the '+(rule==='0101'?'current':'previous')+' turn.'
}
for (const word of ['00','11','01','10','Reset']) {
  const button = document.createElement('button')
  button.className = 'cc-btn'
  button.textContent = word
  button.onclick = () => readRoom(word==='Reset' ? null : word)
  $('turns').appendChild(button)
}
$('room').onchange = () => readRoom()
readRoom()
