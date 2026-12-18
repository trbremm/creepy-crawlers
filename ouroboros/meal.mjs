import {readFileSync} from "node:fs"
import {predictionSheet} from "../volumes/ouro_temporal.mjs"

const {board, jobs} = JSON.parse(readFileSync(0,"utf8"))
const pulse = id => board.sites.map(i => Number(i === id))
function run({stream, contacts, queries, disconnect=false}) {
  const plane = predictionSheet(board)
  if (stream) {
    for (const id of stream) {
      plane.forecast()
      plane.sense(pulse(id))
    }
    // Discard credit, residuals, ages and all transient activity.
    return plane.save().cells.map(c => c.active.map(({id,w}) => ({id,w})))
  }
  const cold = plane.save()
  contacts.forEach((edges,i) => {cold.cells[i].active = edges})
  function next(id) {
    if (id === null) return null
    const copy = predictionSheet(board,cold)
    copy.forecast()
    copy.sense(pulse(id),{freeze:true})
    const scores = copy.forecast({disconnect})
    const best = Math.max(...scores)
    return best>0 && scores.indexOf(best)===scores.lastIndexOf(best) ? scores.indexOf(best) : null
  }
  return queries.map(q => {
    const first = next(q)
    return [first,next(first)]
  })
}
console.log(JSON.stringify(jobs.map(run)))
