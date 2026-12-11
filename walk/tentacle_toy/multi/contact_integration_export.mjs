/** Extract the replay traces from the matched game and physical fixture trials. */
import {readFileSync, writeFileSync} from "node:fs";

const [games, bench, output] = process.argv.slice(2);
const read = file => JSON.parse(readFileSync(file, "utf8"));
const runs = read(games).runs.map(({seed, mode, dropout, deliveries, acts, samples}) => ({
  seed, mode, dropout, deliveries, acts,
  samples: samples.map(({tick, clash, pulses, deliveries}) => ({tick, clash, pulses, deliveries})),
}));
const fixtures = Object.fromEntries(read(bench).trials.filter(row => row.side === 1 && row.indentation === 0.011)
  .map(row => [row.scene, row]));
writeFileSync(output, JSON.stringify({runs, fixtures}) + "\n", {flag:"wx"});
