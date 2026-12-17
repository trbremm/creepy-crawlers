// Test a short held input and release against a twin with the same initial conditions.
function probe({initial, feedback, defaults}, lower=false) {
  const paths = [];
  for (let input=0; input<defaults.length; input++) {
    const idleValue = lower ? defaults[input] : 0;
    const pulseValue = lower ? idleValue * .9 : 1;
    function run(on) {
      let state = initial.slice();
      const trace = [];
      for (let t=0; t<72; t++) {
        const ports = defaults.slice();
        ports[input] = on && t<18 ? pulseValue : idleValue;
        const out = advance(state, ports);
        if (!out.every(x => Number.isFinite(x) && Math.abs(x) < 1e12)) throw Error('unstable');
        state = feedback.map(i => out[i]);
        trace.push(out);
      }
      return trace;
    }
    try {
      const idle = run(false), pulse = run(true), reset = run(true);
      if (JSON.stringify(pulse) !== JSON.stringify(reset)) continue;
      const diff = (t,i) => Math.abs(pulse[t][i] - idle[t][i]);
      if (!feedback.some(i => diff(0,i) > 1e-12)) continue;
      for (let output=0; output<pulse[0].length; output++) {
        const delta = Math.max(...pulse.slice(18).map((_,i) => diff(i+18,output)));
        if (delta > 1e-10) paths.push({input, output, delta: +delta.toPrecision(6),
          ...(lower ? {idleValue, pulseValue} : {})});
      }
    } catch { /* Invalid domains and diverging probes do not qualify. */ }
  }
  if (!paths.length && !lower) return probe({initial, feedback, defaults}, true);
  console.log(JSON.stringify(paths));
}
