// The recursive hive sees candidate observations and asks for one probe at a time.
const {investigate} = require('../docs/recursive-hive/core.js');
const {predictions, truth} = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const examples = [];
for (;;) {
  const result = investigate({
    models: Object.keys(predictions), probes: Object.keys(truth), examples,
    predict: (model,key) => predictions[model][key]
  });
  if (result.status !== 'ask') {
    console.log(JSON.stringify({...result, examples}));
    break;
  }
  examples.push({input: result.ask, observed: truth[result.ask]});
}
