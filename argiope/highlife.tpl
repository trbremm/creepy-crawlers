<div class="cc-controls" id="garden" data-seed="$seed">
  <div class="cc-row"><button type="button" class="cc-btn" id="run">Play</button>
    <button type="button" class="cc-btn" id="step">Step</button>
    <button type="button" class="cc-btn" id="again">Reset</button></div>
  <div class="cc-row"><label for="start">Start with</label>
    <select id="start" class="cc-btn">
      <option value="six">Six neighbours</option><option value="copy">The replicator</option>
      <option value="soup">A scatter of cells</option><option value="blank">Empty board</option>
    </select></div>
  <div class="cc-row"><label for="pace">Steps per second</label>
    <input type="range" min="1" max="8" value="$speed" id="pace"><output id="rate">$speed</output></div>
</div>
<p class="cb-readout">Generation <b id="generation">0</b> · <b id="living">6</b> living cells</p>
<p id="reading" aria-live="polite"></p>
<div class="cc-row"><label for="instant">Inside one decision</label>
  <input type="range" min="1" max="12" value="$instant" id="instant">
  <output id="number">$instant</output></div>
<p>Slide through the pulses. Each row on the right follows one site in the brain. Rust and blue show opposite signs. Darker marks mean a stronger signal.</p>
