// One mount per page. The returned function receives the latest control values.
(() => {
  const get = id => document.getElementById(id);
  const {controls, data} = JSON.parse(get('research').textContent);
  const canvas = get('stage');
  const update = window.mountToy({canvas, pen: Pyro.kit(canvas.getContext('2d')), data, result: get('result')});
  const state = Object.create(null);
  const draw = () => update({...state});
  for (const {id, label, values, min, max, initial} of controls) {
    const row = document.createElement('div');
    row.className = 'cc-row';
    const name = document.createElement('label');
    name.textContent = label;
    row.append(name);
    get('controls').append(row);
    if (values) {
      const group = document.createElement('span');
      group.className = 'cc-seg';
      group.setAttribute('role', 'group');
      group.setAttribute('aria-label', label);
      row.append(group);
      state[id] = values[0];
      for (const value of values) {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'cc-btn';
        button.textContent = value;
        button.setAttribute('aria-pressed', value === state[id]);
        button.onclick = () => {
          state[id] = value;
          for (const b of group.children) b.setAttribute('aria-pressed', b === button);
          draw();
        };
        group.append(button);
      }
    } else {
      const slider = document.createElement('input');
      Object.assign(slider, {type: 'range', id: 'toy-' + id, min, max, value: initial});
      name.htmlFor = slider.id;
      const number = document.createElement('output');
      number.value = state[id] = initial;
      slider.oninput = () => {
        number.value = state[id] = slider.valueAsNumber;
        draw();
      };
      row.append(slider, number);
    }
  }
  draw();
})();
