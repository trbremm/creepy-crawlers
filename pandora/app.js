const thread = document.querySelector('#thread');
const input = document.querySelector('input');
let choices = [];
let busy = false;

function turn(author, message, detail = false) {
  const block = document.createElement('article');
  block.className = author === 'You' ? 'user' : detail ? 'detail' : '';
  const label = document.createElement('small');
  label.textContent = author;
  const body = document.createElement('p');
  body.textContent = message;
  block.append(label, body);
  thread.append(block);
  block.scrollIntoView({block:'nearest'});
  return block;
}

async function ask(message) {
  if (busy || !message) return;
  busy = true;
  input.value = '';
  turn('You', message);
  try {
    const response = await fetch('/chat', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message, previous:choices})
    });
    if (!response.ok) throw Error(response.status);
    const data = await response.json();
    document.querySelector('#count').textContent = data.size + ' local entries';
    choices = data.choices;
    const block = turn('Pandora', data.answer, data.answer.length > 420);
    choices.forEach((name, i) => {
      const button = document.createElement('button');
      button.textContent = (i + 1) + ' · ' + name;
      button.dataset.q = name;
      block.append(button);
    });
    if (choices.length === 0 && /^[A-Z]+: /.test(data.answer)) {
      const copy = document.createElement('button');
      copy.textContent = 'Copy brief';
      copy.onclick = async () => {
        try {
          await navigator.clipboard.writeText(data.answer);
          copy.textContent = 'Copied';
        } catch { copy.textContent = 'Select the text above to copy'; }
      };
      block.append(copy);
    }
    block.scrollIntoView({block: block.offsetHeight > thread.clientHeight ? 'start' : 'nearest'});
  } catch {
    turn('Pandora', 'Could not get a reply. Check the local server and try again.');
    input.value = message;
  } finally {
    busy = false;
    input.focus({preventScroll:true});
  }
}

document.addEventListener('click', event => {
  if (event.target.dataset.q) ask(event.target.dataset.q);
});
document.querySelector('form').onsubmit = event => {
  event.preventDefault();
  ask(input.value.trim());
};
