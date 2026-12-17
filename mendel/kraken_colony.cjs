// Read the existing colony grammar before developing a copy of the archived seed.
const archive = require('../volumes/results/genome_colonies.json');
const {develop} = require('../volumes/genome_colonies.cjs');
function read(g) {
  function keys(value, schema) {
    if (!value || Object.keys(value).sort().join('|') !== Object.keys(schema).sort().join('|'))
      throw Error('Unexpected colony fields');
  }
  keys(g, archive.grammar);
  for (const [part, schema] of Object.entries(archive.grammar)) {
    keys(g[part], schema);
    for (const [key, limit] of Object.entries(schema)) {
      const [lo, hi] = Array.isArray(limit) ? limit : [-limit, limit];
      const v = g[part][key];
      if (!Number.isFinite(v) || v < lo || v > hi) throw Error(part + '.' + key);
    }
  }
  return develop(g);
}
module.exports = {read, founder:archive.lines[0].best.g};
