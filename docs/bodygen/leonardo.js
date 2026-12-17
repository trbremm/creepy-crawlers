// Pen, chalk and wash. Every stroke is in drawing coordinates. No simulation RNG.
(function (root) {
  'use strict';
  const ink = '#492815', chalk = '#a04424', tau = Math.PI * 2;
  const noise = i => Math.sin(i * 17.34 + 1.63) * Math.cos(i * 4.12);
  function pen(P) {
    const g = P.ctx;
    function trace(points, close = false) {
      g.beginPath();
      points.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
      if (close) g.closePath();
    }
    function stroke(width = 1, alpha = 1, colour = ink) {
      g.save();
      g.lineWidth = width;
      g.globalAlpha *= alpha;
      g.strokeStyle = colour;
      g.stroke();
      g.restore();
    }
    function line(points, o = {}) {
      trace(points, o.close);
      stroke(o.w ?? 1.4, o.a ?? 0.9, o.col);
    }
    function guide(a, b) { line([a, b], { col: chalk, a: 0.6, w: 1.15 }); }
    // Clip the nib strokes to each outline. Shade more densely below the midline.
    function shade(size, centre, depth) {
      g.save();
      g.fillStyle = '#ead1a2';
      g.fill();
      stroke(1.7);
      g.clip();
      const step = Math.max(3, Math.min(5, depth / 4));
      for (let pass = 0; pass < 2; pass++) {
        g.beginPath();
        for (let i = -size; i < size; i += step) {
          const y = centre + depth * ((pass ? 0.52 : -0.32) + 0.22 * noise(i));
          const end = centre + depth * 1.6;
          g.moveTo(i, y);
          g.quadraticCurveTo(i + (pass ? -0.3 : 0.5) * depth, y + depth * 0.5,
            i + (pass ? -1 : 0.85) * (end - y), end);
        }
        stroke(pass ? 0.85 : 1.2, 0.72);
      }
      g.restore();
    }
    function ball(x, y, rx, { ry = rx, rot = 0 } = {}) {
      g.save();
      g.translate(x, y);
      g.rotate(rot);
      g.beginPath();
      g.ellipse(0, 0, rx, ry, 0, 0, tau);
      shade(rx + 2 * ry, 0, ry);
      for (let i = 0; i < 4; i++) {
        g.beginPath();
        g.ellipse(-0.7, 0, rx + 1.4, ry + 1.1, 0, i * 1.6, i * 1.6 + 1.23);
        stroke(0.9, 0.6);
      }
      if (rx > 10) {
        guide([-rx * 1.23, 0], [rx * 1.23, 0]);
        for (const sign of [-1, 1]) {
          g.beginPath();
          g.ellipse(0, 0, rx * 0.43, ry, 0, sign * 0.1, Math.PI * 1.94);
          stroke(0.85, 0.65);
        }
      }
      g.restore();
    }
    function tube(points, radii) {
      const r = i => Array.isArray(radii) ? radii[i] : radii;
      for (let i = 1; i < points.length; i++) {
        const [x, y] = points[i-1], dx = points[i][0] - x, dy = points[i][1] - y;
        const L = Math.hypot(dx, dy), a = r(i-1), b = r(i);
        g.save();
        g.translate(x, y);
        g.rotate(Math.atan2(dy, dx));
        trace([[0, -a], [L, -b], [L, b], [0, a]], true);
        shade(L + a * 2, 0, Math.max(a, b));
        guide([-2, 0], [L + 2, 0]);
        if (a > 3) {
          g.beginPath();
          g.ellipse(0, 0, a * 0.36, a, 0, 0, tau);
          stroke(1.2);
          line([[0, -a * 0.7], [L, -b * 0.68]], { w: 0.9 });
        }
        g.restore();
      }
    }
    function curve(points, o = {}) {
      line(points, o);
      if (!o.close) return;
      const [base, a, b] = points;
      for (let i = 0; i <= 16; i++) {
        const f = i / 16;
        line([base, [a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])]], { w: 0.85 });
      }
    }
    function leg(points, radius) {
      const r = Array.isArray(radius) ? radius : [radius, radius * 0.72, radius * 0.27];
      tube(points, r);
      for (let i = 0; i < 2; i++) P.knot(...points[i], Math.max(1.2, r[i] * 1.15));
    }
    return { ...P, ball, tube, leg, curve, line, guide };
  }

  let paper;
  function sheet(g) {
    if (!paper) {
      paper = document.createElement('canvas');
      paper.width = 900;
      paper.height = 680;
      const p = paper.getContext('2d');
      const wash = p.createRadialGradient(420, 290, 90, 450, 340, 620);
      wash.addColorStop(0, '#f6e5c1');
      wash.addColorStop(1, '#d6ad77');
      p.fillStyle = wash;
      p.fillRect(0, 0, 900, 680);
      p.fillStyle = '#76451f20';
      for (let i = 0; i < 60000; i++)
        p.fillRect((i * 371.71) % 900, (i * 31.7 + 270 * noise(i)) % 680, 1 + i % 4, 0.85);
    }
    g.drawImage(paper, 0, 0);
  }

  function study(P, plan, pose) {
    const K = pen(P), g = P.ctx, fish = plan.locomotion === 'undulate';
    const pieces = plan.pieces, n = plan.joints.length;
    const label = (s, x, y, size = 25, colour = ink) => {
      g.fillStyle = colour;
      g.font = 'italic ' + size + 'px Georgia, serif';
      g.fillText(s, x, y);
    };
    const circle = (x, y, r) => {
      g.beginPath();
      g.ellipse(x, y, r, r, 0, 0, tau);
      g.strokeStyle = chalk;
      g.lineWidth = 1.2;
      g.stroke();
    };
    g.save();
    g.textAlign = 'left';
    g.textBaseline = 'alphabetic';
    sheet(g);
    label(fish ? 'On the bending of the spine' : 'On the pairing of the legs', 43, 62, 42);
    label(fish ? 'Fig. I' : 'Fig. II', 772, 58, 28, chalk);
    K.guide([36, 82], [862, 80]);
    K.guide([40, 390], [865, 392]);
    K.guide([444, 410], [446, 649]);
    if (fish) {
      const pts = root.BodyGen.spinePoints(plan, pose.bends);
      const head = pieces[0], end = pieces.at(-1), reach = end.length * (0.36 * end.drag + 0.4);
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
      const left = Math.min(...xs) - reach, right = Math.max(...xs, head.length / 2) + reach;
      const top = Math.max(...ys, head.width / 2) + reach, bottom = Math.min(...ys, -head.width / 2) - reach;
      const scale = Math.min(795 / (right - left), 245 / (top - bottom));
      const x = 450 - (left + right) * scale / 2, y = 228 + (top + bottom) * scale / 2;
      K.guide([48, y], [853, y]);
      root.BodyDraw.drawPlan(K, plan, { ...pose, x, y }, { scale, eyes: true });
      label(n + ' moving joints', 48, 366, 26, chalk);
      label('a.   The joint', 48, 437, 30);
      const i = Math.floor(n / 2), bend = pose.bends[i] * plan.joints[i].axis;
      const tip = [230 - 144 * Math.cos(bend), 533 + 144 * Math.sin(bend)];
      K.tube([[374, 533], [230, 533], tip], [33, 30, 26]);
      circle(230, 533, 45);
      K.guide([230, 467], [230, 599]);
      label('Bend   ' + (bend * 180 / Math.PI).toFixed(1) + '°', 48, 637, 27, chalk);
      label('b.   The eye ring', 477, 437, 30);
      K.ball(615, 532, 106,  { ry: 57 });
      const eyes = plan.mounts.filter(m => m.port === 'eye');
      circle(721, 532, 68);
      for (const m of eyes) {
        const pt = [721 + 68 * Math.cos(m.facing), 532 - 68 * Math.sin(m.facing)];
        K.guide([721, 532], pt);
        P.knot(...pt, 3.6);
      }
      label(eyes.length + ' directions from the nose', 477, 637, 26, chalk);
    } else {
      K.guide([47, 224], [858, 224]);
      const scale = 79;
      const nose = 450 + scale * plan.nose[0];
      // The shell laps over the hip sockets. Keep the actual joint centres fixed.
      const shell = { ...K, ball(x, y, rx, o) {
        K.ball(x, y, rx, { ...o, ry: Math.max(o.ry, scale * pieces[0].width * 0.54) });
      } };
      root.BodyDraw.drawPlan(shell, plan, { ...pose, x: 450, y: 224 }, { scale });
      for (const sign of [-1, 1]) {
        P.knot(nose - 16, 224 + sign * 18, 5);
        K.line([[nose - 8, 224 + sign * 12], [nose + 36, 224 + sign * 28],
          [nose + 68, 224 + sign * 62]], { w: 2 });
      }
      label(pieces.length + ' plates,  ' + plan.limbs.length + ' legs', 48, 366, 26, chalk);
      label('a.   A pair of legs', 48, 437, 30);
      const [l, r] = plan.limbs;
      const unit = 97;
      for (const [i, limb] of [l, r].entries()) {
        const hip = 229 + limb.hip[1] * unit;
        const fx = hip + limb.side * limb.length * unit * Math.cos(pose.legs[i]);
        const fy = 540 - limb.length * unit * Math.sin(pose.legs[i]);
        K.leg([[hip, 540], [(hip + fx) / 2, (fy + 540) / 2 - 18], [fx, fy]], [9, 6, 2]);
        circle(hip, 540, 14);
      }
      K.guide([229, 462], [229, 605]);
      label('Hips   ' + ((l.hip[1] - r.hip[1]) * millimetresPerUnit(plan)).toFixed(1) + ' mm apart', 48, 637, 26, chalk);
      label('b.   Reach of the senses', 477, 437, 30);
      K.ball(599, 534, 37, { ry: 26 });
      const whiskers = plan.mounts.filter(m => m.port === 'whiskers' || m.port === 'tips');
      for (const m of whiskers) {
        const pt = [636 + (m.at[0] - plan.nose[0]) * 14, 534 - m.at[1] * 14];
        K.line([[636, 534], pt], { col: m.port === 'tips' ? ink : chalk, w: 2 });
        circle(...pt, 4);
      }
      label('Four whiskers, two tips', 477, 637, 26, chalk);
    }
    g.restore();
  }
  function millimetresPerUnit(plan) { return plan.unit_m * 1000; }
  root.DaVinci.pen = pen;
  root.DaVinci.study = study;
})(globalThis);
