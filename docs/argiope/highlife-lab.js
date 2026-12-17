// Independent evaluator. Neither the rule nor these outcomes are on the playground.
(() => {
  const button = document.getElementById('probe');
  const results = document.getElementById('probe-results');
  button.addEventListener('click', () => {
    const choice = document.getElementById('colony').value;
    const seed = Number(choice) || 11;
    const brain = choice === 'erasure' ? HighBrain.create(seed, ErasurePlayer)
      : choice === 'swap'
      ? HighBrain.create(seed, {...HighFreeze[seed], weights:SwapReader})
      : HighBrain.create(seed);
    let whole = 0, cut = 0, first;
    for (let mask=0; mask<512; mask++) {
      const bits = Array.from({length:9}, (_,i) => (mask >> i)&1);
      const n = bits.reduce((a,b) => a+b,0)-bits[4];
      const target = Number(n===3 || (bits[4] ? n===2 : n===6));
      const answer = brain.predict(bits);
      const disconnected = brain.predict(bits,true);
      whole += answer === target;
      cut += disconnected === target;
      if (answer !== disconnected && !first) first = bits.join('').match(/.../g).join(' / ');
    }
    results.textContent = 'Seed '+seed+' matched '+whole+' of 512 with all links and '+cut+
      ' of 512 after the cut.'+(first ? ' First changed patch, row by row (1 is alive) — '+first+'.' : '');
  });
})();
