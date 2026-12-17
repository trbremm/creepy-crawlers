<p id="say" aria-live="polite"></p>
      <div class="cc-controls">
        <div class="cc-row"><label>Body</label>
          <span class="cc-seg" id="clouds">
            <button class="cc-btn on" type="button" data-c="1">cloud 1</button>
            <button class="cc-btn" type="button" data-c="2">cloud 2</button>
            <button class="cc-btn" type="button" data-c="3">cloud 3</button></span></div>
        <div class="cc-row"><label>Springs read</label>
          <span class="cc-seg" id="ways">
            <button class="cc-btn on" type="button" data-w="numbered">by number</button>
            <button class="cc-btn" type="button" data-w="toward">toward the dial</button>
            <button class="cc-btn" type="button" data-w="balanced">balanced</button>
            <button class="cc-btn" type="button" data-w="coins">coin flips</button></span></div>
        <div class="cc-row"><label for="dial">Dial</label><input id="dial" type="range" min="0" max="359" step="1" value="$dial"><output id="dialv"></output></div>
        <div class="cc-row"><label>Experience</label>
          <span class="cc-seg"><button class="cc-btn" type="button" id="roll" aria-pressed="false">Let it roll first</button></span></div>
        <div class="cc-row"><label for="move">Roll toward</label><input id="move" type="range" min="0" max="359" step="1" value="$move"><output id="movev"></output></div>
        <div class="cc-row"><label for="secs">for</label><input id="secs" type="range" min="0" max="8" step="0.1" value="$secs"><output id="secsv"></output></div>
        <div class="cc-row"><label for="after">then still for</label><input id="after" type="range" min="0" max="20" step="0.1" value="$after"><output id="afterv"></output></div>
      </div>
