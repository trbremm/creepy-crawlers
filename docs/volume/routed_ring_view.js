(() => {
  const pick = id => document.getElementById(id);
  const canvas = pick("ring-trace");
  const pen = Pyro.kit(canvas.getContext("2d"));
  const fixture = pick("ring-fixture");
  const arm = pick("ring-arm");
  const sink = pick("ring-sink");
  const tickInput = pick("ring-tick");
  const status = pick("ring-status");
  const deadline = pick("ring-deadline");
  const shelfRead = pick("ring-shelf-read");
  const shelfOffset = 8; // Measured shelf read follows the exact deadline by eight ticks.
  const x = tick => 48 + 560 * tick / 97;
  const y = value => 131 - 78 * value;
  const getReplay = () => window.ROUTED_RING_REPLAY.find(row =>
    row.fixture === fixture.value && row.arm === arm.value);

  function draw() {
    const row = getReplay();
    const chosen = Number(sink.value);
    const tick = Number(tickInput.value);
    pen.ground(canvas.width, canvas.height);
    for (const mark of [-1, -.3, 0, .3, 1]) {
      pen.thread([x(0), y(mark)], [x(97), y(mark)], {sag: 0});
      pen.label(String(mark), 11, y(mark) + 4, {size: 12});
    }
    for (const [at] of row.reads) {
      pen.seg(x(at), y(-1.12), x(at), y(1.12), {w: 1, a: .55});
    }
    const traces = [
      ["Exact", row.exact, Pyro.tint("ash", .95), 1.6],
      ["Ring · one tick", row.ring["1"], Pyro.tint("rust", .9), 2],
      ["Ring · two ticks", row.ring["2"], Pyro.tint("sea", .95), 2.4],
    ].filter(([, values]) => values);
    traces.forEach(([label, values, col, w], index) => {
      pen.line(values.map((pair, at) => [x(at), y(pair[chosen])]), {w, col, seed: 64 + index});
      pen.seg(55 + index * 189, 241, 74 + index * 189, 241, {w, col});
      pen.label(label, 81 + index * 189, 246);
      pen.circle(x(tick), y(values[tick][chosen]), 4, {w, col});
    });
    pen.seg(x(tick), y(-1.15), x(tick), y(1.15), {w: 1, a: .75});
    const now = traces.map(([label, values]) => `${label} ${values[tick][chosen].toFixed(2)}`);
    const issued = row.events.find(([at]) => at === tick);
    const event = issued
      ? ` Command ${issued[2] > 0 ? "+1" : "−1"} to ${issued[1] ? "rival" : "target"}.`
      : "";
    status.textContent = `Tick ${tick}. Leaf activity ${row.receivers[tick][chosen].toFixed(2)}. ${now.join(", ")}.${event}`;
  }

  for (const control of [fixture, arm, sink]) control.addEventListener("change", draw);
  tickInput.addEventListener("input", draw);
  function jumpToRead(offset) {
    const reads = getReplay().reads.map(([at]) => at + offset);
    tickInput.value = reads.find(at => at > Number(tickInput.value)) ?? reads[0];
    draw();
  }

  deadline.addEventListener("click", () => jumpToRead(0));
  shelfRead.addEventListener("click", () => jumpToRead(shelfOffset));
  draw();
})();
