/**
 * A handwritten certificate for this fixed batch cost law. The learned
 * comparison and inherited indices are the only feature information.
 * Counters and receipt locations are audit outputs only.
 */
export function scan(log, {fn, cols}, limit = log.length) {
  let first = null, conflict = null, seen = 0, checks = 0, qualified = 0
  next: while (seen < limit && seen < log.length) {
    const row = log[seen++]
    if (row.arm) continue
    for (const x of cols) {
      checks++
      if (fn[2 * Number(row.p[0][x]) + Number(row.p[1][x])] !== '0') continue next
    }
    qualified++
    const net = row.net
    if (!first) first = {at: seen, net}
    else if (net !== first.net) {
      conflict = {at: seen, net}
      break
    }
  }
  // One initialization and one output. Arm read/test. Index, two bits,
  // lookup and test. Net read and empty test, then write or read/compare.
  const cost = 2 + 2 * seen + 5 * checks + 4 * qualified - Number(first !== null)
  return {extend: conflict !== null, cost, seen, checks, qualified, first, conflict}
}
