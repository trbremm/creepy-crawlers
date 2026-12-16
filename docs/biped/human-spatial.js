{
  const canvas = document.getElementById('anatomy-canvas');
  const motion = document.getElementById('anatomy-motion');
  const play = document.getElementById('anatomy-play');
  const scrub = document.getElementById('anatomy-frame');
  const count = document.getElementById('anatomy-count');
  const view = document.getElementById('anatomy-view');
  const cue = document.getElementById('anatomy-cue');
  const status = document.getElementById('anatomy-status');
  const P = Pyro.kit(canvas.getContext('2d'));
  const views = { oblique: -0.75, front: 0, right: -Math.PI / 2, left: Math.PI / 2 };
  const notes = {
    'Hip hinge': 'Both hips fold as the pelvis tips over planted feet. Try the right-side view.',
    'Hip and knee flexion': 'The right hip lifts the thigh and the knee folds the shin beneath it.',
    'Elbow flexion': 'Both forearms rise through different angles while the upper arms stay still.',
    'Spine rotation': 'The shoulders turn over a pelvis that stays facing forward.',
    'Growing up': 'The same named joints grow from a 0.86 m, 12 kg toddler (big head, short legs) to the 1.75 m, 70 kg adult.',
    'Toddler lifts a foot': 'Live physics: the toddler shifts its weight, lifts the other foot, puts it down and shifts back. Only nine gains were schooled.',
    'Grown, same gains': 'The toddler\'s schooled gains, frozen, on the adult body. The gains are written in units of each joint\'s own load, so nothing was retuned.'
  };
  const sides = ['right', 'left'];
  const limb = ['thigh', 'shin', 'foot', 'heel', 'toe', 'upper_arm', 'forearm', 'hand', 'fingertips'];
  const required = ['pelvis', 'abdomen', 'chest', 'neck_base', 'head',
    ...sides.flatMap(side => limb.map(part => side + '_' + part))];

  let landmark, motions, frames;
  let yaw = views.oblique;
  let frame = 0;
  let playback = null;
  let drag = null;

  function draw() {
    const w = canvas.width;
    const h = canvas.height;
    const scale = 258;
    const c = Math.cos(yaw);
    const s = Math.sin(yaw);
    const project = ([x, y, z]) => {
      const depth = x * c + y * s;
      return [w / 2 + scale * (y * c - x * s), h * 0.88 - scale * (z + 0.19 * depth), depth];
    };
    P.ground(w, h);
    for (let i = -3; i <= 3; i++) {
      const offset = i * 0.19;
      P.thread(project([-0.57, offset, 0]), project([0.57, offset, 0]), { sag: 1, a: 0.22 });
      P.thread(project([offset, -0.57, 0]), project([offset, 0.57, 0]), { sag: 1, a: 0.22 });
    }
    if (!frames) return;

    const points = Object.fromEntries(required.map(name => [name, project(frames[frame][landmark[name]])]));
    const marks = [];
    const wash = name => Pyro.tint(name, 0.19);
    const add = (points, paint, bias = 0) => {
      const depth = points.reduce((sum, p) => sum + p[2], 0) / points.length;
      marks.push({ depth: depth + bias, paint });
    };
    const tube = (names, radii, seed, tint) => {
      const path = names.map(name => points[name]);
      add(path, () => P.tube(path, radii.map(r => r * scale), {
        cap: false, knots: false, seed, wash: wash(tint)
      }));
    };
    const oval = (a, b, t, radius, length, seed, tint) => {
      const p = points[a];
      const q = points[b];
      const pos = p.map((v, i) => v + (q[i] - v) * t);
      const rot = Math.atan2(q[1] - p[1], q[0] - p[0]) - Math.PI / 2;
      add([pos], () => P.ball(pos[0], pos[1], radius * scale, {
        ry: length * scale, rot, seed, wash: wash(tint)
      }));
    };
    const joint = (name, radius, seed, highlighted) => {
      const p = points[name];
      add([p], () => {
        P.ball(p[0], p[1], radius * scale, { seed, wash: wash(highlighted ? 'ember' : 'ochre') });
        P.knot(p[0], p[1], highlighted ? 3.2 : 2);
      }, 0.025);
    };

    // Growth replays: thin the drawn segments with the body (1 for the adult).
    const raw = name => frames[frame][landmark[name]];
    const dist = (a, b) => Math.hypot(...raw(a).map((v, i) => v - raw(b)[i]));
    const kt = dist('pelvis', 'neck_base') / 0.585;
    const kh = dist('neck_base', 'head') / 0.115;
    const kl = Math.pow(dist('right_thigh', 'right_shin') / 0.42875, 0.65);
    const hipHinge = motion.value === 'Hip hinge';
    const rotation = motion.value === 'Spine rotation';
    oval('pelvis', 'abdomen', 0.18, kt * (0.106 + Math.abs(c) * 0.029), kt * 0.074, 1, 'ochre');
    oval('abdomen', 'chest', 0.46, kt * (0.091 + Math.abs(c) * 0.022), kt * 0.117, 2, rotation ? 'ember' : 'clay');
    oval('chest', 'neck_base', 0.47, kt * (0.11 + Math.abs(c) * 0.039), kt * 0.164, 3, rotation ? 'ember' : 'ochre');
    tube(['neck_base', 'head'], [0.047 * kh, 0.038 * kh], 4, 'clay');
    oval('head', 'neck_base', 0, 0.078 * kh, 0.114 * kh, 5, 'ochre');

    sides.forEach((side, i) => {
      const name = part => side + '_' + part;
      const segment = (a, b, radii, seed, tint = 'ochre') => tube([name(a), name(b)], radii.map(r => r * kl), seed + 20 * i, tint);
      const hinge = (part, radius, seed, active = false) => joint(name(part), radius * kl, seed + 20 * i, active);
      const raisedLeg = side === 'right' && motion.value === 'Hip and knee flexion';

      tube(['chest', name('upper_arm')], [0.043 * kt, 0.036 * kl], 10 + i, 'clay');
      segment('upper_arm', 'forearm', [0.044, 0.029], 42);
      segment('forearm', 'hand', [0.036, 0.024], 43);
      oval(name('hand'), name('fingertips'), 0.51, 0.032 * kl, 0.092 * kl, 44 + 20 * i, 'clay');
      hinge('upper_arm', 0.041, 45);
      hinge('forearm', 0.032, 46, motion.value === 'Elbow flexion');

      segment('thigh', 'shin', [0.066, 0.044], 47, 'clay');
      segment('shin', 'foot', [0.045, 0.027], 48);
      segment('heel', 'toe', [0.028, 0.024], 49, 'clay');
      hinge('thigh', 0.047, 50, hipHinge || raisedLeg);
      hinge('shin', 0.043, 51, raisedLeg);
      hinge('foot', 0.028, 52);
    });

    marks.sort((a, b) => a.depth - b.depth).forEach(mark => mark.paint());
  }

  function showFrame(index) {
    frame = index;
    scrub.value = frame;
    count.value = (frame + 1) + ' / ' + frames.length;
    scrub.setAttribute('aria-valuetext', 'Frame ' + (frame + 1) + ' of ' + frames.length);
    draw();
  }

  function stop() {
    clearInterval(playback);
    playback = null;
    play.textContent = 'Play';
  }

  function selectMotion() {
    stop();
    frames = motions[motion.value];
    scrub.max = frames.length - 1;
    cue.textContent = (notes[motion.value] || '') + ' Drag the figure to rotate it.';
    showFrame(0);
  }

  motion.addEventListener('change', selectMotion);
  play.addEventListener('click', () => {
    if (playback !== null) {
      stop();
      return;
    }
    if (frame === frames.length - 1) showFrame(0);
    play.textContent = 'Pause';
    playback = setInterval(() => {
      showFrame(frame + 1);
      if (frame === frames.length - 1) stop();
    }, 1000 / 12);
  });
  scrub.addEventListener('input', () => {
    stop();
    showFrame(Number(scrub.value));
  });
  view.addEventListener('change', () => {
    yaw = views[view.value];
    draw();
  });

  canvas.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    drag = { id: event.pointerId, x: event.clientX, yaw };
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', event => {
    if (drag?.id !== event.pointerId || event.clientX === drag.x && yaw === drag.yaw) return;
    yaw = drag.yaw + (event.clientX - drag.x) * Math.PI / canvas.clientWidth;
    view.value = 'custom';
    draw();
  });
  canvas.addEventListener('lostpointercapture', event => {
    if (drag?.id === event.pointerId) drag = null;
  });

  draw();
  const load = url => fetch(url).then(response => {
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
  });
  Promise.all([load('human-spatial-replay.json'), load('growth-replay.json').catch(() => null)])
    .then(([replay, growth]) => {
      if (growth && growth.points.join() === replay.points.join()) Object.assign(replay.motions, growth.motions);
      landmark = Object.fromEntries(replay.points.map((name, i) => [name, i]));
      motions = replay.motions;
      const names = Object.keys(motions);
      const valid = names.length && required.every(name => Object.hasOwn(landmark, name)) &&
        Object.values(motions).every(sweep => sweep.length > 1 && sweep.every(pose =>
          required.every(name => {
            const point = pose[landmark[name]];
            return point?.length === 3 && point.every(Number.isFinite);
          })
        ));
      if (!valid) throw new Error('Unexpected pose data');
      for (const name of names) motion.add(new Option(name, name));
      selectMotion();
      for (const control of [motion, play, scrub, view]) control.disabled = false;
      status.hidden = true;
    })
    .catch(error => {
      status.textContent = 'The pose replay could not load. Reload the page to try again.';
      console.error('Spatial anatomy replay:', error);
    });
}
