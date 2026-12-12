/* Step through the recorded Python write-port trials. */
(() => {
  const fixture = document.getElementById("write-fixture");
  const tick = document.getElementById("write-tick");
  const time = document.getElementById("write-time");
  const input = document.getElementById("write-input");
  const body = document.getElementById("write-rows");
  const names = { unpaired: "Unpaired", paired: "Paired marker", ungated: "Ungated" };

  function draw() {
    const arms = routedLatchReplay[fixture.value];
    const index = Number(tick.value);
    const stimulus = arms.unpaired[index];
    time.value = index;
    const request = stimulus.live ? "Request live" : "Request cancelled";
    const bus = stimulus.fresh ? "fresh payload" : "bus value";
    input.textContent = `${request} · ${bus} ${stimulus.payload}`;
    const rows = Object.entries(arms).map(([arm, trace]) => {
      const { active, receivers, command, held } = trace[index];
      const row = document.createElement("tr");
      const heading = document.createElement("th");
      heading.scope = "row";
      heading.textContent = names[arm];
      row.append(heading);
      const lit = active.map(leaf =>
        `${leaf === 8 ? "rival" : leaf} (${receivers[6 + leaf].toFixed(3)})`).join(", ");
      const address = command.findIndex(value => value !== 0);
      const write = address < 0 ? "—" : `${command[address] > 0 ? "Set" : "Clear"} ${address}`;
      for (const value of [lit || "—", write, held.map(Number).join(" ")]) {
        row.insertCell().textContent = value;
      }
      return row;
    });
    body.replaceChildren(...rows);
  }

  fixture.addEventListener("change", draw);
  tick.addEventListener("input", draw);
  draw();
})();
