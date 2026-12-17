<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<style>
/* VOICE: field notes; short labels. IDEA: a tentacle hanging from a cave roof, run live in MuJoCo, feeding on drifting objects; drawn like the owner's pyrography board (burnt lines, stipple, hatching), pinned at the top while the settings scroll.
   PICTURE: sepia ink on cream; the tentacle tapered, suckers as rust dots. COLOUR: paper, ink, one rust accent, one moss for prey.
   TYPE: Georgia title, system text. LAYOUT: drawing, dashboard row, ladder, controls, notes. */
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#54432f,#d3c3aa);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#a4431c,#e08a5c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box;min-width:0}
html,body{height:100%;overflow:hidden}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
.wrap{max-width:980px;margin:0 auto;height:100dvh;display:flex;flex-direction:column;padding:clamp(8px,2vw,16px) max(3vw,10px) 0}
.stage{flex:0 0 auto}
.dash{flex:1 1 auto;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:8px 0 28px;border-top:1px solid var(--line)}
.tankwrap{width:min(100%,calc(58dvh * 1.6));margin:0 auto}
#status{font-size:14px;margin:4px 0 6px}
h1{font:600 clamp(20px,3vw,28px)/1.1 Georgia,serif;margin:0 0 6px}
h2{font:600 18px Georgia,serif;margin:16px 0 4px}
p{margin:0 0 10px;max-width:72ch}.mute{color:var(--mute)}
#cave{display:block;width:100%;aspect-ratio:16/10;border-radius:10px;border:1px solid var(--line);background:#ead6ab;touch-action:none;cursor:grab}
.hud{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:8px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 8px;min-height:78px;font-size:12px;color:var(--mute)}
.card .ct{display:block;color:var(--ink);opacity:.85;font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase}
.card b{display:block;font-size:20px;color:var(--ink);font-variant-numeric:tabular-nums}
@media(max-width:560px){.hud{grid-template-columns:repeat(2,minmax(0,1fr))}}
.ladder{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:4px 0 8px}
.rung{border:1px solid var(--line);border-radius:10px;padding:5px 8px;font-size:13px;background:var(--panel);color:var(--mute)}
.rung b{display:block;color:var(--ink);font-size:14px}
.rung.on{border-color:var(--acc);box-shadow:inset 0 0 0 2px var(--acc)}
.rung .who{font-size:11px}
.dream{border:1px dashed var(--acc);border-radius:10px;padding:6px 10px;margin:0 0 6px;font-size:14px;color:var(--mute)}.dream b{color:var(--ink)}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0}
button{font:600 15px system-ui;min-height:44px;padding:0 14px;border-radius:22px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
button:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.lab{font-size:13px;color:var(--mute);margin-right:4px;min-width:64px}
table{border-collapse:collapse;font-size:14px;margin:6px 0 12px;width:100%}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:right}td:first-child,th:first-child{text-align:left}
th{font-weight:600}
.scroll{overflow-x:auto}
details{margin-top:10px}summary{cursor:pointer;min-height:44px;display:flex;align-items:center}
.bad{color:light-dark(#a4431c,#f0997b)!important}
.train{border:1px dashed var(--acc);border-radius:10px;padding:8px 10px;margin:4px 0 8px;font-size:14px;color:var(--mute)}.train b{color:var(--ink)}
#spark{display:block;width:100%;height:70px;margin-top:6px}
.knobs td,.knobs th{font-variant-numeric:tabular-nums}
</style>
</head>
<body><style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a><a href="../journal/index.html#material-4" style="display:inline-block;margin:10px;color:inherit">Material toys</a>
<div class="wrap">
  <div class="stage">
  <h1>@@AG:fields:h1@@</h1>
  <div class="tankwrap"><canvas id="cave" width="960" height="600" aria-label="Pyrography-style drawing of a tentacle hanging from a cave roof, catching objects that drift past and bringing them to its mouth"></canvas></div>
  <p class="mute" id="status">@@AG:fields:p@@</p>
  </div>
  <div class="dash">
<div data-material="Yielding hinges">Fast bends build resistance. Try all four games. Archived scores predate this change.</div><label><input id="returnBend" type="checkbox" checked> Feed bend back into the next step</label><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script>
function materialGain() {return document.getElementById('returnBend').checked ? 1 : 0}
</script>

  <div class="row" style="margin-top:0"><span class="lab">Game</span><span id="games"></span></div>
  <div id="feelUI" hidden>
  <div class="hud">
    <div class="card"><span class="ct">Held</span><b id="fHeld">0</b><span id="fHeldS">of 0 objects</span></div>
    <div class="card"><span class="ct">It feels</span><b id="fGuess" style="font-size:15px">–</b><span id="fGuessS">the touch cells' guess</span></div>
    <div class="card"><span class="ct">It was</span><b id="fTruth" style="font-size:15px">–</b><span id="fTruthS">what the hand pressed in</span></div>
    <div class="card"><span class="ct">Now</span><b id="fPhase" style="font-size:15px">–</b><span id="fPhaseS"></span></div>
  </div>
  <div class="ladder" aria-label="Feel, then grab">
    <div class="rung" id="q0"><b>1 · Feel</b><span class="who">1.8 s, the arm is still · learned touch cells</span></div>
    <div class="rung" id="q1"><b>2 · Bend</b><span class="who">1 s, the hand still holds it · learned bend cell</span></div>
    <div class="rung" id="q2"><b>3 · Let go</b><span class="who">2 s, suckers off</span></div>
    <div class="rung" id="q3"><b>4 · Held?</b><span class="who">still touching, less than 10 cm down</span></div>
  </div>
  <div class="row"><span class="lab">Touch</span><span id="fsense"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="fspeed"></span></div>
  <p class="mute" id="fNote" style="font-size:14px"></p>
  </div>
  <div id="touchUI" hidden>
  <div class="hud">
    <div class="card"><span class="ct">In touch</span><b id="tIn">–</b><span id="tInS">of the time since the object arrived</span></div>
    <div class="card"><span class="ct">Skin on it</span><b id="tSeg">0</b><span id="tSegS">segments touching now</span></div>
    <div class="card"><span class="ct">Touches itself</span><b id="tSelf">–</b><span id="tSelfS">of the time, this session</span></div>
    <div class="card"><span class="ct">Now</span><b id="tNow" style="font-size:15px">–</b><span id="tNowS"></span></div>
  </div>
  <div class="row"><span class="lab">Lesson</span><span id="tless"></span></div>
  <div class="row"><span class="lab">Operation</span><span id="tops"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="tspeed"></span></div>
  <p class="mute" id="tNote" style="font-size:14px"></p>
  </div>
  <div id="feedUI">
  <div class="hud">
    <div class="card"><span class="ct">Eaten</span><b id="kEat">0</b><span>brought to the mouth (points)</span></div>
    <div class="card"><span class="ct">Knocked away</span><b id="kLost" class="bad">0</b><span>touched, then out of reach · −<span id="kPun">2</span> each</span></div>
    <div class="card"><span class="ct">Drifted past</span><b id="kPass">0</b><span>never touched, or left alone</span></div>
    <div class="card"><span class="ct">Time</span><b id="kTime">–</b><span>s simulated</span></div>
  </div>
  <div id="fourUI" hidden>
  <div class="row"><span class="lab">Grip</span><span id="grips"></span></div>
  <div class="row"><span class="lab">Operations</span><span id="opsel"></span></div>
  <div class="row"><span class="lab">Speed</span><span id="gspeed"></span></div>
  <p class="mute" id="fourNote" style="font-size:14px"></p>
  </div>
  <div id="soloUI">
  <div class="ladder" id="ladder" aria-label="Feeding ladder">
    <div class="rung" id="r0"><b>1 · Notice</b><span class="who">nearest ball in reach · rule</span></div>
    <div class="rung" id="r1"><b>2 · Reach</b><span class="who">tip to the ball, aimed ahead · hand-written</span></div>
    <div class="rung" id="r2"><b>3 · Grip</b><span class="who">touch → outer suckers on · reflex</span></div>
    <div class="rung" id="r3"><b>4 · To mouth</b><span class="who">carry the ball · hand-written</span></div>
  </div>
  <div class="train" role="group" aria-label="Live training">
    <div class="row" style="margin:0 0 4px"><button id="tr" aria-pressed="true">@@AG:fields:button@@</button><button id="fast" aria-pressed="false">@@AG:fields:button-2@@</button><button id="forget">@@AG:fields:button-3@@</button></div>
    <div id="trTxt">–</div>
    <div class="scroll"><table class="knobs" id="knobs"></table></div>
    <canvas id="spark" width="900" height="70" aria-label="Score of each training window"></canvas>
    <div style="font-size:12px">Each mark is one 30 s window: grey = the current best settings, rust = a variation being tried (filled if it won).</div>
  </div>
  <div class="row"><span class="lab">Stream</span><span id="speeds"></span></div>
  <div class="row"><span class="lab">World</span><span id="dims"></span></div>
  <div class="row"><span class="lab">Medium</span><span id="media"></span></div>
  <div class="row"><span class="lab">Length</span><span id="lens"></span></div>
  <div class="row"><span class="lab">Mouths</span><span id="mouths"></span></div>
  <div class="row"><span class="lab">Brain</span><span id="brains"></span></div>
  <div class="row"><button id="selfc" aria-pressed="true">@@AG:fields:button-4@@</button><button id="shake">@@AG:fields:button-5@@</button><button id="reset">@@AG:fields:button-6@@</button><button id="slow" aria-pressed="false">@@AG:fields:button-7@@</button></div>
  </div>
  </div>
  <h2>@@AG:fields:h2@@</h2>
  <p id="found"></p>
  <details>
    <summary>@@AG:fields:summary@@</summary>
    <p><b>Feel, then grab (everything the arm does is learned).</b> A hand presses an object into the hanging arm: round, square or long, 3 to 15 cm, on either side, somewhere between 0.2 and 1.2 m down. The arm has 16 segments. Each segment has 16 pressure points in a 1 cm skin (the rust dots). <b>Touch cells:</b> every segment runs the same small learned cell. It reads its own pressure points and what its two neighbours say, 90 times during the press, and the cells together answer which segment is touched, on which side, what shape and how big; they also draw what they imagine (the faint rust patch). <b>Bend cell:</b> a second learned cell, 408 numbers, also one copy per segment, gets only two things from that guess (how far below the touch this joint is, and the side) plus its own joint senses and its neighbours' messages, and sets its two muscles. It learned by copying a simple hand-written rule on arms of 8, 12 and 16 segments: joints within 40 cm below the touch curl towards the touched side, and every joint carries its own load. The two cells were never trained together. Suckers are off, so the object stays only if the hook under it holds. The hand, the skin model and the test "held" are hand-written; the touch cells' shape and size guesses are shown but not used.</p>
    <p>@@AG:fields:p-2@@</p>
    <p><b>Four arms from holes (learned cells, changed by operations).</b> Four 16-segment arms come out of holes in the back wall, in water, and feed one mouth in the centre. Each arm lies at its own depth, so the arms pass over and under each other and cannot knot; all of them touch the food. Every arm runs the same learned reach cell (196 numbers, one copy per segment). It was trained only to curl one way, hanging in air, on 8 segments. Nothing was retrained for this; three operations were applied. <b>Reflect:</b> for a target on its other side the same numbers are used mirrored (angle, speed and sideways error negated, the two muscles swapped). <b>Re-anchor:</b> the root joint has no limit, and the root muscle's rest angle creeps after the joint, so the arm can face any way round its hole; the cell is told its root angle from that rest. <b>Replay:</b> when an arm touches something, one reading of its skin is played to the touch cells as if it were a whole trained press, and they say which segment and which side (the rust bracket). With "felt hook" on, the bend cell then curls the arm below the touch round the object, while the reach cell above the touch carries it. Who goes for which object (the nearest free pair first), the sucker reflex and the stream are hand-written.</p>
    <p><b>Water.</b> Switch the medium to water and everything gets buoyancy and drag. The arm has the density of water, so it hangs weightless; small balls and rods are lighter than water and rise slowly, balls hover, big balls and boxes are heavier and sink. (MuJoCo's fluid model supplies the drag; buoyancy is added as a lift of water density ÷ object density.) Measured with the hand-written brain, 20 games of 60 s, side view: water eats less than air: 8 segments 156 against 255, 16 segments 162 against 207. Sinkers are the problem: big balls and boxes go below reach before the arm gets them (about 5% eaten), while rods and floaters do as well as in air or better. With strongly buoyant objects (cork-light and stone-heavy) it was much worse (56 and 82 eaten), and even without drag (98 and 88), so it is the rising and sinking, not the drag, that costs. Water does knock fewer things away when it is strongly buoyant (8 and 2 against 90 and 84).</p>
    <p><b>Shapes.</b> Small balls (1 point), balls (1), big balls (3), rods (2) and boxes (2) drift past. In 20 games of 60 s on 8 segments the hand-written brain ate 70% of the small balls that came by, 63% of the balls, 44% of the boxes, 40% of the rods and 13% of the big balls; on 16 segments a bit less of each. Big balls are the obvious job for two arms.</p>
    <p><b>3-D.</b> Every joint has two hinges at right angles (left/right and forward/back), each with its own muscle pair, so the arm bends in any direction; the segments collide with each other. Balls drift across at different depths. The view is an angled room: shadows on the floor and thin drop lines show where things are in depth. Same brain, same game. In 20 games of 60 s the 3-D arm ate 41% less than the 2-D one on 8 segments (175 against 298; it catches often but holds on to only 23% of its catches) and knocked fewer balls away (31 against 47). The mouths and solid-arm switches apply to 2-D only.</p>
    <p><b>The stream.</b> Balls drift across from either side at a steady speed, up to three at a time, a new one at most every 2 s. A ball keeps drifting until the tentacle touches it; after that it is an ordinary floating ball. An untouched ball that reaches the far side is gone. A touched ball that ends up beyond the dashed ring (1.6 m from the base, the arm's length) is gone too, and that is the punished event: it costs 2 points. Balls bounce off the roof and the floor. The arm is solid: its segments collide with each other, so it cannot tie itself into a loop by passing through itself (switch it off to compare), and the brain has a gentle pull back towards straight. A touched ball left alone for 10 s fades away without a penalty. If the arm carries a ball for 6 s without getting it to the mouth, it lets go and cannot grab that ball again for 3 s.</p>
    <p><b>The brain</b> is hand-written. It picks the nearest ball inside the ring, aims a little ahead of a drifting ball, pulls the tip there with a spring that knows the arm's geometry, cancels gravity with MuJoCo's own numbers, turns on the outer suckers at the first touch, then carries the ball so it lands on the mouth. Each wanted joint torque is split into the two muscles of the pair, with a little co-contraction.</p>
    <p><b>Live training</b> tunes four knobs of that brain while you watch: the spring's pull (kp), its damping (kd), the co-contraction and the lead (how far ahead of a drifting ball it aims). Score of a 30 s window = balls eaten − 2 × balls knocked away. Windows alternate: the best settings so far, then a random variation of them. The variation wins if it beats the average of the best settings' last three windows by more than 1. Fast ×8 runs the simulation eight times faster so training gets somewhere sooner.</p>
  </details>
  </div>
</div>
<script type="module">
// Apply drag once per control interval. Free objects keep their own dynamics.
const hinges = new WeakMap()
function resist(m,d){
  let joints=hinges.get(d)
  if(!joints){
    joints=[]
    for(let i=0;i<m.njnt;i++){
      if(m.jnt_type[i]===3) joints.push({index:m.jnt_dofadr[i]})
    }
    hinges.set(d,joints)
  }
  const gain=materialGain(), velocity=d.qvel
  for(const joint of joints){
    const i=joint.index, bend=HyperBench.point(joint,Math.tanh(velocity[i]/3))
    velocity[i]*=1-gain*Math.abs(bend)
  }
}

// Tentacle toy core: MuJoCo model + the shared segment cell (tentskill.py, motor, 356 numbers) + hand-written controllers.
// Python parity of the cell path checked in Node (parity.mjs). Plain script: the page inlines it; Node evaluates it.
// Objects of different size and shape for the 2-D world too (owner, 2026-12-05). Same kinds as the 3-D toy.
const KINDS2 = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
// Water (owner, 2026-12-05: "Would buoyancy be possible to add?"): MuJoCo's fluid option gives drag but no buoyancy here, so buoyancy is
// gravity compensation = water density / object density (above 1 rises, below 1 sinks). The arm has the density of water: neutral.
var WATER_RHO_STRONG = { small: 600, ball: 1000, big: 1300, rod: 800, box: 1500 }, WATER_RHO_MILD = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
var WATER_RHO = WATER_RHO_MILD;   // mild by default: things drift up or down slowly
function makeSim(mj, R, n, brain, mode, body = 'motor', opts = {}) {
  const L = 1.6, BASEZ = 2.2, JMAX = 1.2, M = 3, H = 12, NI = 20, NO = 8, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS2) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS2[1]);
  const K = POOL.length;
  const MOUTHS = [[0.75, 1.45], [-0.75, 1.45]];   // moved out from (±0.32, 1.88): 3-4x more eaten over 30 games;   // a mouth on either side of the base (owner, 2026-12-05)
  const MUS = body !== 'motor', na = MUS ? 2 * n : n;   // muscle bodies: 2 actuators per joint (R pulls one way, L the other), then the suckers
  const ROOT = opts.root || 'fixed';   // 'fixed' | 'arm' (anchored swing + telescope segment) | 'rail' (arm on a ceiling rail); owner, 2026-12-05
  let xml = MUS ? R.xml[body + '_' + n] : R.xml[String(n)];
  xml = xml.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');   // balls hit the roof and a floor at 0.4 m (owner, 2026-12-05); before, the roof's bits let balls pass through
  if (opts.water) { if (opts.waterDrag !== false) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>'); xml = xml.replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos'); }
  if (opts.shapes) { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  if (ROOT !== 'fixed') xml = xml.replace('<body name="base" pos="0 0 2.2">', '<body name="base" pos="0 0 2.2" mocap="true">');
  const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
  const bid = [], gid = [], fb = [], fg = [];
  for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); }
  // collision bits: segments 1 (outer half 1|4), balls 2/1. A carried ball collides only with the outer half (bit 4), so the arm can cross
  // over itself without the ball wedging in the inner half (owner, 2026-12-05: the ball got stuck when the arm crossed itself).
  const fdof = []; for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  // muscle k: torque = G a(R) ... with G (1 - q/th) and damping: from MuJoCo's affine gain [G, -G/th, -c] (tentacle.py muscles=True)
  const mg = k => [m.actuator_gainprm[10 * k], -m.actuator_gainprm[10 * k + 1], -m.actuator_gainprm[10 * k + 2]];
  const gear = Array.from({ length: n }, (_, k) => MUS ? mg(k)[0] : m.actuator_gear[6 * k]), mk = Array.from({ length: n }, (_, k) => mg(k)[1]), mc = Array.from({ length: n }, (_, k) => mg(k)[2]), stiff = Array.from({ length: n }, (_, k) => m.jnt_stiffness[k]);
  let theta0 = MUS ? null : (R.theta[brain] || null);   // the learned cells speak motor torques: motor body only
  let up = Array.from({ length: n }, () => [0, 0, 0]), down = Array.from({ length: n }, () => [0, 0, 0]);
  const S = { water: !!opts.water, n, m, d, t: 0, tgt: [0.5, 1.2], ball: [], held: -1, eaten: 0, stage: 'reach', suck: new Array(n).fill(0), touch: new Array(n).fill(0), P: [], tq: new Array(n).fill(0), MOUTH: MOUTHS[0], MOUTHS, twoMouths: true, mode, brain, grip: 0, stageT: 0 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, z: 1.2, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 1] });
  S.points = 0; S.eatenBy = {}; S.kinds = KINDS2;
  for (let k = n >> 1; k < n; k++) m.geom_contype[gid[k]] = 5;
  if (opts.selfCollide) for (let k = 0; k < n; k++) { m.geom_conaffinity[gid[k]] |= 1; m.body_conaffinity[bid[k]] |= 1; }   // MuJoCo also filters by body-level bits, set when the model is compiled   // segments touch each other (MuJoCo skips parent-child pairs): no passing through itself
  S.crossFix = true;
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300; S.dropped = 0; S.gripCT = 0; S.mealCT = 0; S.carryCT = 0; S.lost = 0; S.passed = 0; S.faded = 0; S.lostT = -9; S.reachR = 1.6;
  // the anchored root: shoulder (sx, BASEZ) [sx moves on the rail], pivot = shoulder + r (sin phi, -cos phi), |phi| <= pi/2, 0 <= r <= RMAX.
  // No dynamics (a MuJoCo mocap body); the pivot and the shoulder each move at most VMAX m/s.
  const RMAX = opts.rmax ?? 0.6, VMAX = opts.vmax ?? 0.6, RAILW = opts.railw ?? 1.8, HANG = opts.hang ?? 0.9;
  S.root = ROOT; S.sh = 0; S.piv = [0, BASEZ]; S.segMove = 0; S.rootMove = 0;
  function clampPivot(x, z, sx) { let dx = x - sx, dz = Math.min(z, BASEZ) - BASEZ; const r = Math.hypot(dx, dz); if (r > RMAX) { dx *= RMAX / r; dz *= RMAX / r; } return [sx + dx, BASEZ + dz]; }
  function rootPlan(tgt, dt) {   // where to stand: the pivot HANG above the target, as near as the shoulder's half-disc allows
    if (ROOT === 'rail') { const want = Math.max(-RAILW, Math.min(RAILW, tgt[0])), st = VMAX * dt; S.sh += Math.max(-st, Math.min(st, want - S.sh)); }
    const g = clampPivot(tgt[0], tgt[1] + HANG, S.sh), ex = g[0] - S.piv[0], ez = g[1] - S.piv[1], e = Math.hypot(ex, ez), st = VMAX * dt;
    const np = e > st ? [S.piv[0] + ex * st / e, S.piv[1] + ez * st / e] : g; return clampPivot(np[0], np[1], S.sh);
  }
  function ballBits() { for (let i = 0; i < K; i++) { const h = S.crossFix && i === S.held; m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
  function act(X) {
    const theta = S.stage === 'mouth' && S.carry ? S.carry : theta0;   // step 4 may have its own cell (learned in imagination)
    const i1 = NI * H, j1 = i1 + H, j2 = j1 + NO * H, h = new Array(H), o = new Array(NO);
    for (let a = 0; a < H; a++) { let s = theta[i1 + a]; for (let k = 0; k < NI; k++) s += theta[a * NI + k] * X[k]; h[a] = Math.tanh(s); }
    for (let b = 0; b < NO; b++) { let s = theta[j2 + b]; for (let a = 0; a < H; a++) s += theta[j1 + b * H + a] * h[a]; o[b] = Math.tanh(s); } return o;
  }
  function points() {
    const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), lb = bid[n - 1];
    P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P;
  }
  function sense() {
    const touch = new Array(n).fill(0), ballTouch = new Array(K).fill(false), segBall = new Array(n).fill(-1);
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1]; let f = 0;
      for (let k = 0; k < 2 * (c.dim - 1); k++) f += d.efc_force[c.efc_address + k];
      const k1 = gid.indexOf(g1), k2 = gid.indexOf(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (k1 >= 0) touch[k1] += Math.abs(f); if (k2 >= 0) touch[k2] += Math.abs(f);
      if (k1 >= 0 && b2 >= 0) { ballTouch[b2] = true; segBall[k1] = b2; } if (k2 >= 0 && b1 >= 0) { ballTouch[b1] = true; segBall[k2] = b1; }
      if (c.delete) c.delete();   // each .get() makes a wasm-side copy: free it, or memory grows without end
    }
    return { touch, ballTouch, segBall };
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) { if (kind) return -1; i = 0; }
    const a = m.jnt_qposadr[mj.mj_name2id(m, 3, 'fj' + i)], v = m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0;   // turned by ang in the picture plane (rods)
    for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false }); mj.mj_forward(m, d); return i;
  };
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1;   // parked objects off-stage neither rise nor sink
    const a = m.jnt_qposadr[mj.mj_name2id(m, 3, 'fj' + i)], v = m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)];
    d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false;
  }
  S.kick = function (seed) {   // the training start: small random bend (as World.reset), still
    let s = seed >>> 0; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    for (let k = 0; k < n; k++) { const u = Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd()); d.qpos[k] = u * 0.25 * 8 / n; d.qvel[k] = 0; }
    mj.mj_forward(m, d); S.P = points();
  };
  S.kick(1);
  S.step = function () {
    const P = points(), q = [], v = [], a = []; let sum = 0;
    for (let k = 0; k < n; k++) { q.push(d.qpos[k]); v.push(d.qvel[k]); sum += q[k]; a.push(sum); }
    const { touch, ballTouch, segBall } = sense();
    for (let i = 0; i < K; i++) if (S.ball[i].on) { const p = ballPos(i); S.ball[i].x = p[0]; S.ball[i].z = p[1]; { const f2 = fb[i]; S.ball[i].ax = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]]; } if (Math.abs(p[0]) > 3 || p[1] < -0.5 || p[1] > 2.6) park(i); }
    // streaming balls (owner, 2026-12-05): a ball drifts across until the tentacle touches it, then it is an ordinary ball. A streaming ball that
    // leaves the far side is gone (passed); a touched ball knocked beyond the arm's reach is gone too (lost: the punished event).
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue;
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; if (S.held === i) S.held = -1; }
      else if (b.touched && Math.hypot(b.x - S.piv[0], b.z - S.piv[1]) > LOSTR && S.held !== i) { S.lostAt = [b.x, b.z]; park(i); S.lost++; S.lostT = S.t; }
      else if (b.touched && S.held !== i && S.t - b.tt > FADE) { park(i); S.faded++; } }   // left alone for 10 s after a touch: it fades (not punished)
    // goal (hunt: the hand-written ladder; the cell only ever sees a target point)
    let reflex = false;
    if (S.mode === 'hunt') {
      if (S.held >= 0 && !S.ball[S.held].on) S.held = -1;
      if (S.held < 0) {
        let hit = -1; for (let k = n >> 1; k < n; k++) if (segBall[k] >= 0 && S.ball[segBall[k]].on && !(S.t < (S.ball[segBall[k]].noCatch || 0))) hit = segBall[k];   // caught by the outer half only
        if (hit >= 0) { S.held = hit; S.stageT = 0; S.mouthPick = null; S.carryCT = 0; }
      }
      if (S.held >= 0) { let c = 0; for (let k = 0; k < n; k++) if (segBall[k] === S.held) c++; S.gripCT += c * TICK * 0.002; S.carryCT += c * TICK * 0.002; }   // segment-seconds touching the held ball
      if (S.held >= 0) {
        const b = S.ball[S.held], MS = S.twoMouths ? S.MOUTHS : [S.MOUTHS[0]], MOUTH = (S.mouthPick && MS.includes(S.mouthPick)) ? S.mouthPick : (S.mouthRule === 'far' ? MS.reduce((p, q) => Math.hypot(b.x - q[0], b.z - q[1]) > Math.hypot(b.x - p[0], b.z - p[1]) ? q : p) : S.mouthRule === 'left' ? MS[MS.length - 1] : MS.reduce((p, q) => Math.hypot(b.x - q[0], b.z - q[1]) < Math.hypot(b.x - p[0], b.z - p[1]) ? q : p)); S.MOUTH = S.mouthPick = MOUTH; /* the mouth is chosen once per catch */ const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        // still stuck to the tentacle? (contact, or within 1.5 radii of the surface)
        if (!ballTouch[S.held]) S.grip++; else S.grip = 0;
        if (S.grip > 25) { S.held = -1; S.stage = 'reach'; }
        else if (S.stageT > CARRYMAX) { b.noCatch = S.t + 3; S.held = -1; S.stage = 'reach'; S.dropped++; S.carryCT = 0; }   // stuck carrying for 6 s: let go (it cannot re-grab this ball for 3 s)
        else if (dm < 0.2 + (b.r || 0.05)) { S.points += b.pts || 1; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(S.held); S.held = -1; S.eaten++; S.mealCT += S.carryCT; S.carryCT = 0; S.stage = 'eat'; S.stageT = 0; }
        else { S.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const bx = S.piv[0], bz = S.piv[1], r = Math.hypot(gx - bx, gz - bz); if (ROOT === 'fixed' && r > 1.45) { gx = bx + (gx - bx) * 1.45 / r; gz = bz + (gz - bz) * 1.45 / r; } S.tgt = [gx, Math.min(gz, 2.0)]; reflex = true; }
      }
      if (S.held < 0) {
        let best = -1, bd = 1e9; const tip = P[n];
        for (let i = 0; i < K; i++) if (S.ball[i].on && Math.hypot(S.ball[i].x - S.piv[0], S.ball[i].z - S.piv[1]) < S.reachR) { const dd = Math.hypot(S.ball[i].x - tip[0], S.ball[i].z - tip[1]); if (dd < bd) { bd = dd; best = i; } }
        if (best >= 0) { S.stage = S.stage === 'eat' && S.stageT < 40 ? 'eat' : 'reach'; S.tgt = [S.ball[best].x + (S.ball[best].flow || 0) * (S.lead ?? 0.4), S.ball[best].z]; }
        else S.stage = 'idle';
      }
      S.stageT++;
    }
    ballBits();
    const tgt = S.tgt, tip = P[n], tip0 = [P[n][0], P[n][1]], piv0 = [S.piv[0], S.piv[1]], gflag = S.mode === 'hunt' ? 1 : 0;
    let tq = new Array(n).fill(0), sk = new Array(n).fill(0);
    if (theta0) {
      const nerve = S.cmd ? [S.cmd[0], S.cmd[1], 0, 0, 0] : [tgt[0] / L, (tgt[1] - BASEZ) / L, (tip[0] - tgt[0]) / L, (tip[1] - tgt[1]) / L, 0];   // S.cmd: the body school's command socket
      const nu = [], nd = [];
      for (let k = 0; k < n; k++) {
        const dx = tgt[0] - P[k + 1][0], dz = tgt[1] - P[k + 1][1], u0 = -Math.sin(a[k]), u1 = -Math.cos(a[k]), w0 = Math.cos(a[k]), w1 = -Math.sin(a[k]);
        const X = [q[k] / JMAX, Math.tanh(v[k] / 5), Math.sin(a[k]), Math.cos(a[k]), Math.tanh(touch[k] / 5), d.ctrl[na + k] > 0.5 ? 1 : 0,
          ...(k > 0 ? down[k - 1] : [0, 0, 0]), ...(k < n - 1 ? up[k + 1] : [0, 0, 0]), ...nerve, ...(S.cmd ? [k === 0 ? 1 : 0, 0] : [(dx * u0 + dz * u1) / L, (dx * w0 + dz * w1) / L]), 1];
        const o = act(X); tq[k] = o[0]; sk[k] = o[1] > 0 ? 1 : 0; nu.push(o.slice(2, 5)); nd.push(o.slice(5, 8));
      }
      up = nu; down = nd;
    } else if (brain === 'hand') {   // HandCtl: gravity comp + Jacobian-transpose spring to the target + damping (kp 40, kd 10: best of a 12-point grid)
      const kp = S.kp ?? 40, kd = S.kd ?? 10, ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); vx += rz * v[k]; vz += -rx * v[k]; }
      for (let k = 0; k < n; k++) {
        const tau = d.qfrc_bias[k] - d.qfrc_gravcomp[k] + stiff[k] * q[k] + gear[k] * (kp * (Jx[k] * ex + Jz[k] * ez) - kd * (Jx[k] * vx + Jz[k] * vz)) / L - (S.kpost || 0) * gear[k] * q[k];   // kpost: a gentle pull towards straight (anti-knot, owner 2026-12-05)
        tq[k] = Math.max(-1, Math.min(1, tau / gear[k]));
      }
    }
    if (reflex) for (let k = n >> 1; k < n; k++) sk[k] = 1;   // grip reflex while carrying: the outer half's suckers on
    if (MUS) {   // a wanted torque (fraction of full) -> the muscle pair: difference bends, sum stiffens; a little co-contraction (0.2) always
      for (let k = 0; k < n; k++) {
        const tau = tq[k] * gear[k], q0 = d.qpos[k], v0 = d.qvel[k]; let sg = S.cc ?? 0.2, dl = 0;
        for (let it = 0; it < 2; it++) { dl = (tau + mk[k] * sg * q0 + mc[k] * sg * v0) / gear[k]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
        d.ctrl[k] = Math.max(0, Math.min(1, (sg + dl) / 2)); d.ctrl[n + k] = Math.max(0, Math.min(1, (sg - dl) / 2)); d.ctrl[na + k] = sk[k];
      }
      S.act = Array.from({ length: n }, (_, k) => [d.ctrl[k], d.ctrl[n + k]]);
    } else for (let k = 0; k < n; k++) { d.ctrl[k] = tq[k]; d.ctrl[n + k] = sk[k]; }
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const v = fdof[i]; d.qvel[v] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[v + k] = 0; else d.qvel[v + 1] = 0; } }   // in water a drifting object still rises or sinks
    resist(m,d); if (ROOT === 'fixed') for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    else { const calm = opts.calm && (Math.hypot(tip[0] - tgt[0], tip[1] - tgt[1]) < 0.35 || (S.held >= 0 && S.stageT < 40));   // post-hoc: hold the root still near the target and while the grip sets
      const goal = calm ? [S.piv[0], S.piv[1]] : rootPlan(tgt, TICK * 0.002), a0 = [S.piv[0], S.piv[1]];
      for (let i = 1; i <= TICK; i++) { d.mocap_pos[0] = a0[0] + (goal[0] - a0[0]) * i / TICK; d.mocap_pos[2] = a0[1] + (goal[1] - a0[1]) * i / TICK; mj.mj_step(m, d); }
      S.piv = goal; }
    S.t += TICK * 0.002; S.P = points();
    { let x = false; const Q = S.P; for (let a = 0; a < n && !x; a++) for (let b = a + 2; b < n; b++) { const p = Q[a], q2 = Q[a + 1], r = Q[b], u = Q[b + 1];   // does the arm cross itself?
        const d1 = (q2[0] - p[0]) * (r[1] - p[1]) - (q2[1] - p[1]) * (r[0] - p[0]), d2 = (q2[0] - p[0]) * (u[1] - p[1]) - (q2[1] - p[1]) * (u[0] - p[0]), d3 = (u[0] - r[0]) * (p[1] - r[1]) - (u[1] - r[1]) * (p[0] - r[0]), d4 = (u[0] - r[0]) * (q2[1] - r[1]) - (u[1] - r[1]) * (q2[0] - r[0]);
        if (d1 * d2 < 0 && d3 * d4 < 0) { x = true; break; } } S.crossed = x; S.crossT = (S.crossT || 0) + (x ? 1 : 0); }
    { const pm = Math.hypot(S.piv[0] - piv0[0], S.piv[1] - piv0[1]), tm = Math.hypot(S.P[n][0] - tip0[0] - (S.piv[0] - piv0[0]), S.P[n][1] - tip0[1] - (S.piv[1] - piv0[1])); S.rootMove += pm; S.segMove += tm; } S.touch = touch; S.suck = sk; S.tq = tq;
    S.dist = Math.hypot(S.P[n][0] - tgt[0], S.P[n][1] - tgt[1]);
    return S;
  };
  S.setTheta = function (th) { theta0 = th; };
  S.reset = function (seed) {   // a fresh episode on the same model (dreams reuse one model)
    mj.mj_resetData(m, d); S.dropped = 0; S.gripCT = 0; S.mealCT = 0; S.carryCT = 0; S.lost = 0; S.passed = 0; S.faded = 0; S.sh = 0; S.piv = [0, BASEZ]; S.segMove = 0; S.rootMove = 0; up = Array.from({ length: n }, () => [0, 0, 0]); down = Array.from({ length: n }, () => [0, 0, 0]);
    for (let i = 0; i < K; i++) park(i); S.held = -1; S.eaten = 0; S.grip = 0; S.stage = 'reach'; S.stageT = 0; S.t = 0; S.kick(seed);
  };
  S.stickBall = function () {   // the lift lesson's start: a ball pressed against the tip's sucker side
    const P = points(), a = P[n - 1], b = P[n], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, r = 0.018 + 0.05;
    const i = S.dropBall(b[0] - dx / l * 0.03 - dz / l * r * 0.98, b[1] - dz / l * 0.03 + dx / l * r * 0.98); S.held = i; return i;
  };
  S.free = function () { try { d.delete(); m.delete(); } catch (e) {} };
  S.P = points();
  return S;
}

// Live tuning (owner, 2026-12-05: "and if we can live punish that"). A hill-climber on four knobs of the hand-written brain:
// kp, kd (the Jacobian spring), cc (muscle co-contraction) and lead (how far ahead of a streaming ball it aims).
// Score of a 30 s window = balls eaten - PUN x balls knocked out of reach. Windows alternate: champion, candidate, champion, ...
// A candidate replaces the champion if it beats the mean of the champion's last 3 windows by more than 1.
function makeTuner(seed = 1, PUN = 2, WIN = 30, MODE = 'plain', CW = 0.05) {
  let s = seed >>> 0; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
  const T = { champ: { kp: 40, kd: 10, cc: 0.2, lead: 0.4 }, cand: null, phase: 'champ', champHist: [], hist: [], kept: 0, tried: 0, t0: 0, e0: 0, l0: 0, g0: 0, m0: 0, PUN, WIN, MODE, CW, last: null };
  const lim = { kp: [5, 200], kd: [1, 60], cc: [0.02, 0.8], lead: [0, 1] }, cl = (k, v) => Math.max(lim[k][0], Math.min(lim[k][1], v));
  function perturb(c) { return { kp: cl('kp', c.kp * Math.exp(0.3 * gauss())), kd: cl('kd', c.kd * Math.exp(0.3 * gauss())), cc: cl('cc', c.cc * Math.exp(0.3 * gauss())), lead: cl('lead', c.lead + 0.15 * gauss()) }; }
  T.knobs = () => T.phase === 'cand' ? T.cand : T.champ;
  T.apply = S => Object.assign(S, T.knobs());
  T.start = S => { T.t0 = S.t; T.e0 = S.eaten; T.l0 = S.lost; T.g0 = S.gripCT; T.m0 = S.mealCT; T.apply(S); };
  T.score = S => (S.eaten - T.e0) - T.PUN * (S.lost - T.l0) + (T.MODE === 'contact' ? T.CW * (S.gripCT - T.g0) : T.MODE === 'meal' ? T.CW * (S.mealCT - T.m0) : 0);
  T.tick = S => {   // call after each S.step(); returns true when a window ended
    if (S.t - T.t0 < T.WIN) return false;
    const sc = Math.round(T.score(S) * 10) / 10; T.hist.push({ phase: T.phase, sc, eat: S.eaten - T.e0, grip: S.gripCT - T.g0, knobs: { ...T.knobs() } }); if (T.hist.length > 200) T.hist.shift();
    if (T.phase === 'champ') { T.champHist.push(sc); if (T.champHist.length > 3) T.champHist.shift(); T.cand = perturb(T.champ); T.phase = 'cand'; }
    else { const base = T.champHist.reduce((a, b) => a + b, 0) / T.champHist.length; T.tried++;
      T.last = { sc, base, keep: sc > base + 1 };
      if (T.last.keep) { T.champ = T.cand; T.kept++; T.champHist = [sc]; }
      T.cand = null; T.phase = 'champ'; }
    T.start(S); return true;
  };
  return T;
}

// 3-D tentacle (owner, 2026-12-05: "Could we 2.5D this? So that the tentacle also moves in 3D?").
// Built from the 2-D redesigned-muscle model: every joint gets a second hinge at right angles (bend left/right AND forward/back),
// and a second antagonist muscle pair for it. Self-collision on (no knots), roof and floor solid.
// Feeding game: balls drift across at different depths until touched; knocked out of reach = lost; one mouth point.
// Plain script: Node evaluates it with makeSim3 at the end; the toy page inlines it.
function make3dXml(xml2, n) {
  let x = xml2;
  x = x.replace(/<joint name="j(\d+)" type="hinge" axis="0 1 0"([^>]*)\/>/g, (m0, k, rest) => `<joint name="j${k}" type="hinge" axis="0 1 0"${rest}/><joint name="k${k}" type="hinge" axis="1 0 0"${rest}/>`);
  x = x.replace(/contype="1" conaffinity="2"/g, 'contype="1" conaffinity="3"');   // segments touch each other (parent-child pairs are skipped by MuJoCo)
  for (let k = n >> 1; k < n; k++) x = x.replace(new RegExp(`(<geom name="g${k}"[^>]*?)contype="1"`), '$1contype="5"');   // outer half also meets a carried ball (bit 4)
  x = x.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>',
    '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');
  // second muscle pair per segment, after the existing actuators: F (forward) and B (back) on joint k<k>
  const acts = [...x.matchAll(/<general name="mR(\d+)" joint="j\d+"([^>]*)\/>/g)];
  let add = ''; for (const a of acts) add += `<general name="mF${a[1]}" joint="k${a[1]}"${a[2]}/>`;
  for (const a of x.matchAll(/<general name="mL(\d+)" joint="j\d+"([^>]*)\/>/g)) add += `<general name="mB${a[1]}" joint="k${a[1]}"${a[2]}/>`;   // B copies L (pulls the other way)
  x = x.replace('</actuator>', add + '</actuator>');
  return x;
}
// Objects of different size and shape (owner, 2026-12-05). Three of each in a pool; at most three in play.
const KINDS3 = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
// Water (owner, 2026-12-05: "Would buoyancy be possible to add?"): MuJoCo's fluid option gives drag but no buoyancy here, so buoyancy is
// gravity compensation = water density / object density (above 1 rises, below 1 sinks). The arm has the density of water: neutral.
var WATER_RHO_STRONG = { small: 600, ball: 1000, big: 1300, rod: 800, box: 1500 }, WATER_RHO_MILD = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
var WATER_RHO = WATER_RHO_MILD;   // mild by default: things drift up or down slowly
function makeSim3(mj, R, n, opts = {}) {
  const L = 1.6, BASE = [0, 0, 2.2], TICK = 10, sl = L / n;
  let xml = make3dXml(R.xml['musc24_' + n], n);
  if (opts.water) { if (opts.waterDrag !== false) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>'); xml = xml.replace(/<body name="(s\d+)" pos/g, '<body name="$1" gravcomp="1" pos'); }
  const POOL = []; if (opts.shapes !== false) for (const kd of KINDS3) for (let c = 0; c < 3; c++) POOL.push(kd); else for (let c = 0; c < R.K; c++) POOL.push(KINDS3[1]);
  const K = POOL.length;
  { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
  const bid = [], gid = [], jid = [], fb = [], fg = [], fdof = [];
  for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); jid.push(mj.mj_name2id(m, 3, 'j' + k), mj.mj_name2id(m, 3, 'k' + k)); }
  for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  const NJ = 2 * n, dof = jid.map(j => m.jnt_dofadr[j]), qa = jid.map(j => m.jnt_qposadr[j]), stiff = jid.map(j => m.jnt_stiffness[j]);
  // actuators in file order: mR 0..n-1, mL n..2n-1, suckers 2n..3n-1, mF 3n..4n-1, mB 4n..5n-1. Joint index h: 2k = j<k> (pair R/L), 2k+1 = k<k> (pair F/B)
  const pos = h => (h & 1) ? 3 * n + (h >> 1) : (h >> 1), neg = h => (h & 1) ? 4 * n + (h >> 1) : n + (h >> 1), SUCK = k => 2 * n + k;
  const G = [], MK = [], MC = []; for (let h = 0; h < NJ; h++) { const r = pos(h); G.push(m.actuator_gainprm[10 * r]); MK.push(-m.actuator_gainprm[10 * r + 1]); MC.push(-m.actuator_gainprm[10 * r + 2]); }
  const MOUTH = opts.mouth || [0.75, 0, 1.45], STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300;
  const S = { water: !!opts.water, n, m, d, t: 0, ball: [], held: -1, stage: 'reach', stageT: 0, grip: 0, tgt: [0, 0, 1.2], P: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, lostAt: null, lostT: -9, MOUTH,
    kp: 40, kd: 10, cc: 0.2, lead: 0.4, kpost: 0.03, limp: !!opts.limp, dims: 3, suck: new Array(n).fill(0), act: null, crossT: 0, catches: 0, reachR: 1.6 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, y: 0, z: 1.2, flow: 0, touched: false, tt: 0, noCatch: 0, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 0, 1] });
  S.points = 0; S.eatenBy = {}; S.kinds = KINDS3;
  function points() {   // base of each segment, then the tip
    const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]]), lb = bid[n - 1];
    P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 1] - d.xmat[9 * lb + 5] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P;
  }
  function sense() {
    const segBall = new Array(n).fill(-1), ballTouch = new Array(K).fill(false); let self = false;
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1], k1 = gid.indexOf(g1), k2 = gid.indexOf(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (k1 >= 0 && b2 >= 0) { segBall[k1] = b2; ballTouch[b2] = true; } if (k2 >= 0 && b1 >= 0) { segBall[k2] = b1; ballTouch[b1] = true; }
      if (k1 >= 0 && k2 >= 0) self = true;
      if (c.delete) c.delete();
    }
    return { segBall, ballTouch, self };
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1;   /* parked objects off-stage neither rise nor sink */ const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; if (S.held === i) S.held = -1; }
  S.dropBall = function (x, y, z, vx = 0, kind = null, yaw = 0) {
    const i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = y; d.qpos[a + 2] = z;
    { const c = Math.cos(yaw / 2), s2 = Math.sin(yaw / 2), h = Math.SQRT1_2; d.qpos[a + 3] = c * h; d.qpos[a + 4] = c * h; d.qpos[a + 5] = s2 * h; d.qpos[a + 6] = s2 * h; }   // lying flat, turned by yaw (rods lie across)
    for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, x, y, z, flow: vx, touched: false, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { for (let i = 0; i < K; i++) { const h = i === S.held; m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  S.kick = function (seed = 1) {   // a random gentle start pose
    let s = seed >>> 0; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    for (let h = 0; h < NJ; h++) d.qpos[qa[h]] = (r() - 0.5) * 0.3; mj.mj_forward(m, d); S.P = points();
  };
  S.step = function () {
    const P = S.P = points(), tip = P[n];
    const { segBall, ballTouch, self } = sense(); if (self) S.crossT++;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue; const p = ballPos(i); b.x = p[0]; b.y = p[1]; b.z = p[2]; { const fb2 = fb[i]; b.ax = [d.xmat[9 * fb2 + 2], d.xmat[9 * fb2 + 5], d.xmat[9 * fb2 + 8]]; }
      if (Math.abs(p[0]) > 3 || Math.abs(p[1]) > 3 || p[2] < -0.5 || p[2] > 2.6) { park(i); continue; }
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; }
      else if (b.touched && S.held !== i && dist(p, BASE) > LOSTR) { S.lostAt = p; S.lostT = S.t; park(i); S.lost++; }
      else if (b.touched && S.held !== i && S.t - b.tt > FADE) { park(i); S.faded++; } }
    // the ladder
    if (S.held >= 0 && !S.ball[S.held].on) S.held = -1;
    if (S.held < 0) { let hit = -1; for (let k = n >> 1; k < n; k++) { const i = segBall[k]; if (i >= 0 && S.ball[i].on && S.t >= S.ball[i].noCatch) hit = i; }
      if (hit >= 0) { S.held = hit; S.stageT = 0; S.grip = 0; S.catches++; } }
    let reflex = false;
    if (S.held >= 0) {
      const b = S.ball[S.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[k] === S.held) still = true;
      S.grip = still ? 0 : S.grip + 1; const bp = [b.x, b.y, b.z], dm = dist(bp, MOUTH);
      if (S.grip > 25) { S.held = -1; S.stage = 'reach'; }
      else if (S.stageT > CARRYMAX) { b.noCatch = S.t + 3; S.held = -1; S.stage = 'reach'; S.dropped++; }
      else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(S.held); S.held = -1; S.eaten++; S.stage = 'eat'; S.stageT = 0; }
      else { S.stage = 'mouth'; reflex = true; let g = [tip[0] + MOUTH[0] - b.x, tip[1] + MOUTH[1] - b.y, tip[2] + MOUTH[2] - b.z]; const r = dist(g, BASE); if (r > 1.45) g = g.map((v, a) => BASE[a] + (v - BASE[a]) * 1.45 / r); g[2] = Math.min(g[2], 2.0); S.tgt = g; }
    }
    if (S.held < 0) {
      let best = -1, bd = 1e9; for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on || dist([b.x, b.y, b.z], BASE) > S.reachR) continue; const dd = dist([b.x, b.y, b.z], tip); if (dd < bd) { bd = dd; best = i; } }
      if (best >= 0) { const b = S.ball[best]; S.tgt = [b.x + (b.flow || 0) * S.lead, b.y, b.z]; if (S.stage !== 'eat' || S.stageT > 40) S.stage = 'reach'; }
      else if (S.fixTgt) { S.stage = 'reach'; S.tgt = S.fixTgt; }   // tests: a fixed target
      else { S.stage = 'wait'; S.tgt = [0.35, 0, 1.0]; }
    }
    S.stageT++;
    // hand-written brain in 3-D: gravity comp + Jacobian-transpose spring + damping + a gentle pull to straight, split into muscle pairs
    const e = [S.tgt[0] - tip[0], S.tgt[1] - tip[1], S.tgt[2] - tip[2]], J = [];
    let v = [0, 0, 0];
    for (let h = 0; h < NJ; h++) { const j = jid[h], ax = [d.xaxis[3 * j], d.xaxis[3 * j + 1], d.xaxis[3 * j + 2]], an = [d.xanchor[3 * j], d.xanchor[3 * j + 1], d.xanchor[3 * j + 2]], r = [tip[0] - an[0], tip[1] - an[1], tip[2] - an[2]];
      const Jh = [ax[1] * r[2] - ax[2] * r[1], ax[2] * r[0] - ax[0] * r[2], ax[0] * r[1] - ax[1] * r[0]]; J.push(Jh); const qd = d.qvel[dof[h]]; v = [v[0] + Jh[0] * qd, v[1] + Jh[1] * qd, v[2] + Jh[2] * qd]; }
    S.act = [];
    for (let h = 0; h < NJ; h++) {
      const q0 = d.qpos[qa[h]], v0 = d.qvel[dof[h]], Jh = J[h];
      let tau = d.qfrc_bias[dof[h]] - d.qfrc_gravcomp[dof[h]] + stiff[h] * q0 + G[h] * (S.kp * (Jh[0] * e[0] + Jh[1] * e[1] + Jh[2] * e[2]) - S.kd * (Jh[0] * v[0] + Jh[1] * v[1] + Jh[2] * v[2])) / L - S.kpost * G[h] * q0;
      tau = Math.max(-G[h], Math.min(G[h], tau));
      let sg = S.cc, dl = 0; for (let it = 0; it < 2; it++) { dl = (tau + MK[h] * sg * q0 + MC[h] * sg * v0) / G[h]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
      const a1 = Math.max(0, Math.min(1, (sg + dl) / 2)), a2 = Math.max(0, Math.min(1, (sg - dl) / 2)); d.ctrl[pos(h)] = a1; d.ctrl[neg(h)] = a2; S.act.push([a1, a2]);
    }
    for (let k = 0; k < n; k++) { S.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[SUCK(k)] = S.suck[k]; }
    if (S.limp) { for (let i = 0; i < m.nu; i++) d.ctrl[i] = 0; S.suck.fill(0); S.act = S.act.map(() => [0, 0]); }
    ballBits();
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const vv = fdof[i]; d.qvel[vv] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[vv + k] = 0; else d.qvel[vv + 1] = 0; } }   // in water a drifting object still rises or sinks
    resist(m,d); for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    S.t += TICK * 0.002; S.P = points();
    return S;
  };
  S.free = function () { try { d.delete(); m.delete(); } catch (e) {} };
  mj.mj_forward(m, d); S.P = points();
  return S;
}

// Two-arm tentacle feeding (owner, 2026-12-05): one or two tentacles with the redesigned muscles, a shared ball stream and one mouth.
// Each arm runs the hand-written brain. Who goes for which ball is decided by a coordination policy:
//   'blind'   nearest ball in own reach, even if the other arm is after it
//   'claim'   nearest ball the other arm is not after
//   'imagine' each free arm tries its options in a copy of the physics (both arms, balls, mouth) for 1 s and takes the best
//   'central' one central brain tries joint assignments for all free arms in the copy and hands out the jobs
// Plain script: Node evaluates it with makeTwo at the end.
// Learned reach cell (mirror school, seed 2) for arms with brain 'cell': per segment, inputs [q, qd, error in the segment frame, place, messages];
// DIAL: hidden activity scaled along the curl eigenvector v; blend w mixes the original (s = 1) and the mirrored copy (s = -1) (owner: "mirror and combine").
var CELL_NIN = 11, CELL_H = 12, CELL_NOUT = 4;
function cellNet(p, x, out, v, s) {
  const H = CELL_H, NIN = CELL_NIN, NOUT = CELL_NOUT, h = new Float64Array(H);
  for (let i = 0; i < H; i++) { let a = p[NIN * H + i]; for (let j = 0; j < NIN; j++) a += p[i * NIN + j] * x[j]; h[i] = Math.tanh(a); }
  if (v && s !== 1) { let dt = 0; for (let i = 0; i < H; i++) dt += h[i] * v[i]; for (let i = 0; i < H; i++) h[i] += (s - 1) * dt * v[i]; }
  const o0 = NIN * H + H; for (let o = 0; o < NOUT; o++) { let a = p[o0 + H * NOUT + o]; for (let i = 0; i < H; i++) a += p[o0 + o * H + i] * h[i]; out[o] = a; }
}
var KINDS_D = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
var WATER_RHO_D = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
function makeTwo(mj, R, n, opts = {}) {
  const L = 1.6, BASEZ = 2.2, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS_D) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS_D[1]);
  const K = POOL.length;
  const SPEC = opts.armSpec || (opts.arms || [-0.6, 0.6]).map(x => ({ x, z: BASEZ, up: false })), ARMX = SPEC.map(a => a.x), NA = SPEC.length, MOUTH = opts.mouth || (NA === 1 ? [0.75, 1.45] : [0, 1.5]);
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300;
  // ---------- model: copy the one-arm tentacle per arm, renamed and moved; arms collide with each other, not with themselves ----------
  const X = R.xml['musc24_' + n], t0 = X.indexOf('<body name="base"'), t1 = X.indexOf('<body name="f0"'), a0 = X.indexOf('<actuator>') + 10, a1 = X.indexOf('</actuator>');
  const tent = X.slice(t0, t1), act = X.slice(a0, a1);
  let trees = '', acts = '';
  for (let a = 0; a < NA; a++) {
    const p = 'AB'[a];
    let t = tent.replace(/name="(base|s\d+|j\d+|g\d+)"/g, `name="${p}$1"`).replace('pos="0 0 2.2"', `pos="${SPEC[a].x} 0 ${SPEC[a].z}"${SPEC[a].up ? ' euler="0 3.14159265 0"' : ''}`);   // up: stands on the floor
    if (NA > 1) t = t.replace(/contype="1" conaffinity="2"/g, opts.selfCollide ? (a === 0 ? 'contype="1" conaffinity="11"' : 'contype="8" conaffinity="11"') : (a === 0 ? 'contype="1" conaffinity="10"' : 'contype="8" conaffinity="3"'));
    if (opts.water) t = t.replace(/<body name="(\w?s\d+)" pos/g, '<body name="$1" gravcomp="1" pos');
    trees += t;
    acts += act.replace(/name="(mR\d+|mL\d+|a\d+)"/g, `name="${p}$1"`).replace(/joint="(j\d+)"/g, `joint="${p}$1"`).replace(/body="(s\d+)"/g, `body="${p}$1"`);
  }
  let xml = X.slice(0, t0) + trees + X.slice(t1, a0) + acts + X.slice(a1);
  xml = xml.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');   // balls hit the roof and a floor at 0.4 m (owner, 2026-12-05); before, the roof's bits let balls pass through
  if (opts.water) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>');
  if (opts.shapes) { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
  const fb = [], fg = [], fdof = [];
  for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  const arms = [];
  for (let a = 0; a < NA; a++) {
    const p = 'AB'[a], A = { i: a, bid: [], gid: [], jid: [], dof: [], qa: [], piv: [SPEC[a].x, SPEC[a].z], up: !!SPEC[a].up, brain: SPEC[a].brain || 'hand', w: SPEC[a].w || 0, msgA: Array.from({ length: n }, () => [0, 0]), msgB: Array.from({ length: n }, () => [0, 0]), held: -1, stage: 'reach', stageT: 0, grip: 0, carryCT: 0, job: -1, tgt: [ARMX[a], 1.2], P: [], suck: new Array(n).fill(0), touch: new Array(n).fill(0), act: null, catches: 0 };
    for (let k = 0; k < n; k++) {
      A.bid.push(mj.mj_name2id(m, 1, p + 's' + k)); A.gid.push(mj.mj_name2id(m, 5, p + 'g' + k)); const j = mj.mj_name2id(m, 3, p + 'j' + k);
      A.jid.push(j); A.dof.push(m.jnt_dofadr[j]); A.qa.push(m.jnt_qposadr[j]);
    }
    A.R = Array.from({ length: n }, (_, k) => 3 * n * a + k); A.Lm = A.R.map(r => r + n); A.S = A.R.map(r => r + 2 * n);   // actuators in file order: per arm R pulls, L pulls, suckers
    A.gear = A.R.map(r => m.actuator_gainprm[10 * r]); A.mk = A.R.map(r => -m.actuator_gainprm[10 * r + 1]); A.mc = A.R.map(r => -m.actuator_gainprm[10 * r + 2]); A.stiff = A.jid.map(j => m.jnt_stiffness[j]);
    for (let k = n >> 1; k < n; k++) m.geom_contype[A.gid[k]] |= 4;   // outer half also meets a carried ball (bit 4)
    arms.push(A);
  }
  const gArm = new Map(); arms.forEach(A => A.gid.forEach((g, k) => gArm.set(g, [A.i, k])));
  const S = { water: !!opts.water, cell: opts.cell || null, kpost: 0.03, points: 0, eatenBy: {}, kinds: KINDS_D, n, m, d, t: 0, arms, ball: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, MOUTH, policy: opts.policy || 'claim', kp: 40, kd: 10, cc: 0.2, lead: 0.4, decideEvery: 25, horizon: 50, imagSteps: 0, lostAt: null, lostT: -9 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, z: 1.2, flow: 0, touched: false, tt: 0, noCatch: 0, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 1] });
  function points(A) { const P = A.bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), lb = A.bid[n - 1]; P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P; }
  function sense() {
    const segBall = arms.map(() => new Array(n).fill(-1)), touch = arms.map(() => new Array(n).fill(0)), ballTouch = new Array(K).fill(false); let clash = false;
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1]; let f = 0;
      for (let k = 0; k < 2 * (c.dim - 1); k++) f += d.efc_force[c.efc_address + k];
      const s1 = gArm.get(g1), s2 = gArm.get(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (s1) touch[s1[0]][s1[1]] += Math.abs(f); if (s2) touch[s2[0]][s2[1]] += Math.abs(f);
      if (s1 && b2 >= 0) { ballTouch[b2] = true; segBall[s1[0]][s1[1]] = b2; } if (s2 && b1 >= 0) { ballTouch[b1] = true; segBall[s2[0]][s2[1]] = b1; }
      if (s1 && s2 && s1[0] !== s2[0]) clash = true;
      if (c.delete) c.delete();
    }
    return { segBall, touch, ballTouch, clash };
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1; const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO_D[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false, x, z, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { const held = new Set(arms.map(A => A.held)); for (let i = 0; i < K; i++) { const h = held.has(i); m.geom_contype[fg[i]] = h ? 0 : 2; m.geom_conaffinity[fg[i]] = h ? 4 : 1; } }
  const inReach = (A, b) => b.on && Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) < LOSTR;
  const heldBy = i => arms.some(A => A.held === i);
  // ---------- coordination ----------
  function nearestFor(A, exclude) {
    let best = -1, bd = 1e9; const tip = A.P[n] || A.piv;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!inReach(A, b) || heldBy(i) || exclude.has(i)) continue; const dd = Math.hypot(b.x - tip[0], b.z - tip[1]); if (dd < bd) { bd = dd; best = i; } }
    return best;
  }
  function claimJobs() {   // greedy by distance: the closest (arm, ball) pair first
    const free = arms.filter(A => A.held < 0), taken = new Set(), out = new Map(), pairs = [];
    for (const A of free) { const tip = A.P[n] || A.piv; for (let i = 0; i < K; i++) { const b = S.ball[i]; if (inReach(A, b) && !heldBy(i)) pairs.push([Math.hypot(b.x - tip[0], b.z - tip[1]), A.i, i]); } }
    pairs.sort((p, q) => p[0] - q[0]);
    for (const [, a, i] of pairs) if (!out.has(a) && !taken.has(i)) { out.set(a, i); taken.add(i); }
    for (const A of free) if (!out.has(A.i)) out.set(A.i, -1);
    return out;
  }
  function options(A) { const o = [-1]; for (let i = 0; i < K; i++) if (inReach(A, S.ball[i]) && !heldBy(i)) o.push(i); return o; }
  let IM = null;   // the imagination: a second copy of the same world
  function imagine(jobs, ghost = -1) {   // play the world forward with these jobs fixed; return the predicted score
    if (!IM) IM = makeTwo(mj, R, n, { ...opts, policy: 'fixed', imagination: true });
    IM.copyFrom(S); for (const A of IM.arms) A.job = jobs.has(A.i) ? jobs.get(A.i) : A.job; IM.setGhost(ghost);
    const c0 = IM.arms.map(A => A.catches);
    for (let s = 0; s < S.horizon; s++) IM.step();
    S.imagSteps += S.horizon;
    let sc = 3 * IM.eaten - 2 * IM.lost - IM.clash / S.horizon * 5;
    for (const A of IM.arms) {
      if (A.i === ghost) continue;
      sc += A.catches - c0[A.i];
      if (A.held >= 0) { const b = IM.ball[A.held]; sc -= Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]); }
      else if (A.job >= 0 && IM.ball[A.job].on) { const b = IM.ball[A.job], tip = A.P[n]; sc -= Math.hypot(b.x - tip[0], b.z - tip[1]); }
      else sc -= 0.8;   // idle or its ball is gone: a flat cost, so waiting is not free
    }
    return sc;
  }
  function decide() {
    const free = arms.filter(A => A.held < 0);
    for (const A of free) if (A.job >= 0 && (!S.ball[A.job].on || heldBy(A.job) || !inReach(A, S.ball[A.job]))) { A.job = -1; S.needDecide = true; }
    if (S.policy === 'blind') { for (const A of free) A.job = nearestFor(A, new Set()); return; }
    if (S.policy === 'claim' || S.policy === 'fixed') { if (S.policy === 'claim') { const j = claimJobs(); for (const A of free) A.job = j.get(A.i); } return; }
    if (S.t - (S.lastDecide ?? -9) < S.decideEvery * TICK * 0.002 - 1e-9 && !S.needDecide) return;
    S.lastDecide = S.t; S.needDecide = false; if (!free.length) return;
    const base = claimJobs();   // what the others will do if nobody thinks: the claim rule
    if (S.policy === 'imagine' || S.policy === 'selfish') {   // each free arm plans alone; the other arm is played by its current job (or the claim rule's guess)
      const plan = new Map();
      for (const A of free) {
        let best = -1, bs = -1e9;
        for (const o of options(A)) { const j = new Map(); for (const B of arms) if (B !== A && B.held < 0) j.set(B.i, B.job >= 0 ? B.job : base.get(B.i)); j.set(A.i, o); const sc = imagine(j, S.policy === 'selfish' ? arms.find(B => B !== A)?.i ?? -1 : -1); if (sc > bs) { bs = sc; best = o; } }
        plan.set(A.i, best);
      }
      for (const A of free) A.job = plan.get(A.i);
    } else if (S.policy === 'central') {   // one brain tries every joint assignment of the free arms
      let combos = [new Map()];
      for (const A of free) { const nx = []; for (const c of combos) for (const o of options(A)) { const q = new Map(c); q.set(A.i, o); nx.push(q); } combos = nx; }
      let best = null, bs = -1e9; for (const c of combos) { const sc = imagine(c); if (sc > bs) { bs = sc; best = c; } }
      for (const A of free) A.job = best.get(A.i);
    }
  }
  // ---------- one control tick (0.02 s) ----------
  S.step = function () {
    for (const A of arms) A.P = points(A);
    const { segBall, touch, ballTouch, clash } = sense(); if (clash) S.clash++;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue; const p = ballPos(i); b.x = p[0]; b.z = p[1]; { const f2 = fb[i]; b.ax = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]]; }
      if (Math.abs(p[0]) > 3 || p[1] < -0.5 || p[1] > 2.6) { park(i); continue; }
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; }
      else if (b.touched && !heldBy(i) && arms.every(A => Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) > LOSTR)) { S.lostAt = [b.x, b.z]; S.lostT = S.t; park(i); S.lost++; }
      else if (b.touched && !heldBy(i) && S.t - b.tt > FADE) { park(i); S.faded++; } }
    for (const A of arms) {   // catches and the carry ladder
      if (A.held >= 0 && !S.ball[A.held].on) A.held = -1;
      if (A.held < 0 && A.i !== S.ghost) { let hit = -1; for (let k = n >> 1; k < n; k++) { const i = segBall[A.i][k]; if (i >= 0 && S.ball[i].on && !heldBy(i) && S.t >= S.ball[i].noCatch) hit = i; }
        if (hit >= 0) { A.held = hit; A.stageT = 0; A.grip = 0; A.catches++; A.job = -1; } }
      if (A.held < 0 && A.wasHeld) S.needDecide = true; A.wasHeld = A.held >= 0;
    }
    decide();
    for (const A of arms) {
      let reflex = false; const P = A.P;
      if (A.held >= 0) {
        const b = S.ball[A.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[A.i][k] === A.held) still = true;
        A.grip = still ? 0 : A.grip + 1; const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        if (A.grip > 25) { A.held = -1; A.stage = 'reach'; }
        else if (A.stageT > CARRYMAX) { b.noCatch = S.t + 3; A.held = -1; A.stage = 'reach'; S.dropped++; }
        else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(A.held); A.held = -1; S.eaten++; A.stage = 'eat'; A.stageT = 0; }
        else { A.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const r = Math.hypot(gx - A.piv[0], gz - A.piv[1]); if (r > 1.45) { gx = A.piv[0] + (gx - A.piv[0]) * 1.45 / r; gz = A.piv[1] + (gz - A.piv[1]) * 1.45 / r; } A.tgt = [gx, Math.min(gz, 2.0)]; reflex = true; }
      }
      if (A.held < 0) {
        if (A.job >= 0 && S.ball[A.job].on) { const b = S.ball[A.job]; A.stage = A.stage === 'eat' && A.stageT < 40 ? 'eat' : 'reach'; A.tgt = [b.x + (b.flow || 0) * S.lead, b.z]; }
        else { A.stage = 'wait'; const out = NA === 1 ? 0 : (Math.sign(A.piv[0]) || -1); A.tgt = A.up ? [A.piv[0] + out * 0.45, A.piv[1] + 0.6] : [A.piv[0] + out * 0.45, NA > 1 && arms.some(B => B.up) ? 1.6 : 1.05]; }   // waiting: hang a little outwards, out of the other's way
      }
      A.stageT++;
      // hand-written brain: gravity comp + Jacobian-transpose spring + damping, turned into muscle pairs
      const tgt = A.tgt, tip = P[n], ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); const v = d.qvel[A.dof[k]]; vx += rz * v; vz += -rx * v; }
      if (A.brain === 'cell' && S.cell) {   // the learned cell (trained hanging, in air); w blends in the eigen-mirrored copy
        const C = S.cell, x = new Float64Array(CELL_NIN), out = new Float64Array(CELL_NOUT), nA = [], nB = [], clip = u => Math.max(-1.5, Math.min(1.5, u));
        for (let k = 0; k < n; k++) {
          const b2 = A.bid[k], ax = [-d.xmat[9 * b2 + 2], -d.xmat[9 * b2 + 8]], lat = [-ax[1], ax[0]], eAx = ex * ax[0] + ez * ax[1], eLat = ex * lat[0] + ez * lat[1];
          const q0 = d.qpos[A.qa[k]], v0 = d.qvel[A.dof[k]], pa = k > 0 ? A.msgA[k - 1] : [0, 0], na = k < n - 1 ? A.msgA[k + 1] : [0, 0];
          x[0] = q0; x[1] = v0 * 0.2; x[2] = clip(eLat * 2); x[3] = clip(eAx * 2); x[4] = k / (n - 1); x[5] = pa[0]; x[6] = pa[1]; x[7] = na[0]; x[8] = na[1]; x[9] = 1; x[10] = 0;
          cellNet(C.p, x, out, C.v, 1); let aR = 1 / (1 + Math.exp(-out[0])), aL = 1 / (1 + Math.exp(-out[1])); nA.push([Math.tanh(out[2]), Math.tanh(out[3])]);
          if (A.w > 0) { const pb = k > 0 ? A.msgB[k - 1] : [0, 0], nb = k < n - 1 ? A.msgB[k + 1] : [0, 0]; x[5] = pb[0]; x[6] = pb[1]; x[7] = nb[0]; x[8] = nb[1];
            cellNet(C.p, x, out, C.v, -1); nB.push([Math.tanh(out[2]), Math.tanh(out[3])]); aR = (1 - A.w) * aR + A.w / (1 + Math.exp(-out[0])); aL = (1 - A.w) * aL + A.w / (1 + Math.exp(-out[1])); } else nB.push([0, 0]);
          d.ctrl[A.R[k]] = aR; d.ctrl[A.Lm[k]] = aL; A.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];
        }
        A.msgA = nA; A.msgB = nB;
      } else
      for (let k = 0; k < n; k++) {
        const q0 = d.qpos[A.qa[k]], v0 = d.qvel[A.dof[k]];
        const tau = Math.max(-A.gear[k], Math.min(A.gear[k], d.qfrc_bias[A.dof[k]] - d.qfrc_gravcomp[A.dof[k]] + A.stiff[k] * q0 + A.gear[k] * (S.kp * (Jx[k] * ex + Jz[k] * ez) - S.kd * (Jx[k] * vx + Jz[k] * vz)) / L - S.kpost * A.gear[k] * q0));
        let sg = S.cc, dl = 0; for (let it = 0; it < 2; it++) { dl = (tau + A.mk[k] * sg * q0 + A.mc[k] * sg * v0) / A.gear[k]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
        d.ctrl[A.R[k]] = Math.max(0, Math.min(1, (sg + dl) / 2)); d.ctrl[A.Lm[k]] = Math.max(0, Math.min(1, (sg - dl) / 2));
        A.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];
      }
      A.act = Array.from({ length: n }, (_, k) => [d.ctrl[A.R[k]], d.ctrl[A.Lm[k]]]); A.touch = touch[A.i];
    }
    ballBits();
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const v = fdof[i]; d.qvel[v] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[v + k] = 0; else d.qvel[v + 1] = 0; } }
    resist(m,d); for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    S.t += TICK * 0.002; for (const A of arms) A.P = points(A);
    return S;
  };
  S.copyFrom = function (O) {   // load another world's full state (the imagination does this before each "what if")
    for (let i = 0; i < m.nq; i++) d.qpos[i] = O.d.qpos[i]; for (let i = 0; i < m.nv; i++) d.qvel[i] = O.d.qvel[i]; for (let i = 0; i < m.nu; i++) d.ctrl[i] = O.d.ctrl[i];
    d.time = O.d.time; S.t = O.t;
    S.ball.forEach((b, i) => Object.assign(b, O.ball[i]));
    S.arms.forEach((A, a) => { const B = O.arms[a]; Object.assign(A, { held: B.held, stage: B.stage, stageT: B.stageT, grip: B.grip, job: B.job, tgt: B.tgt.slice(), catches: 0 }); });
    Object.assign(S, { eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, kp: O.kp, kd: O.kd, cc: O.cc, lead: O.lead });
    mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  };
  const gBits = arms.map(A => A.gid.map(g => [m.geom_contype[g], m.geom_conaffinity[g]]));
  S.ghost = -1;
  S.setGhost = function (gh) {   // an arm that is in the world but not in this imagination: no collisions, no catches
    if (gh === S.ghost) return; S.ghost = gh;
    arms.forEach((A, a) => A.gid.forEach((g, k) => { m.geom_contype[g] = a === gh ? 0 : gBits[a][k][0]; m.geom_conaffinity[g] = a === gh ? 0 : gBits[a][k][1]; }));
    if (gh >= 0 && arms[gh].held >= 0) arms[gh].held = -1;
  };
  S.free = function () { try { if (IM) IM.free(); d.delete(); m.delete(); } catch (e) {} };
  mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  return S;
}

// Feel, then grab (the tentacle thread's tentfeel.py, tenttouch.py, tentcomb.py; LOG_tentacle.md 2026-12-05 / 06). Plain script: the page
// inlines it; Node evaluates it. Everything the arm does here is learned:
//   touch school   one small cell on every segment (a GRU on its own 16 pressure points plus its two neighbours' messages) guesses
//                  which segment is touched, on which side, what shape and size, and draws what it imagines (24 x 24). 16 segments.
//   bend cell      one shared cell (16 units, 408 numbers) that copied a scale-free local rule on 8, 12 and 16 segments: joints just
//                  below the touch curl towards the touched side, every joint holds itself against gravity. Its only touch input is the
//                  touch school's guess (where the touch ends relative to this joint, the side, its own segment length).
// The world is the same as in training: the object is pressed in (1.8 s, the arm only feels), the hand holds it for 1 s while the arm
// acts, then lets go for 2 s. Suckers are off, so the arm has to hold the object by its shape.
// Parity with Python is checked in Node (feelparity.mjs).
function makeFeel(mj, FW, opts = {}) {
  const N = 16, L = 1.6, SL = L / N, BASEZ = 2.2, JMAX = 1.2, R0 = 0.05, R1 = 0.018, KP = 8, HS = 0.01, TICK = 10, DTT = 0.02, TA = 1.0, TB = 2.0, MASS = 0.1, REACH = 0.4;
  const T_APP = 0.4, T_LIGHT = 0.3, T_LHOLD = 0.3, T_PRESS = 0.4, T_HOLD = 0.4, NT = Math.round((T_APP + T_PRESS + T_HOLD + T_LIGHT + T_LHOLD) / DTT), NOISE = 0.0002;
  const radii = Array.from({ length: N }, (_, k) => R0 + (R1 - R0) * k / (N - 1)), SEGS = []; for (let k = 0; k < N; k++) if (k * SL >= 0.2 - 1e-9 && k * SL < 1.2 - 1e-9) SEGS.push(k);
  const SHAPES = ['round', 'square', 'long'];
  const F64 = o => { const r = {}; for (const k in o) r[k] = Float64Array.from(o[k]); return r; }, WB = F64(FW.bend), WT = F64(FW.touch);
  // ---- geometry shared with the touch school
  function sdf(shape, size, rot, cx, cz, X, Z) {      // signed distance from (X across, Z down from the ceiling) to the object; negative inside
    X -= cx; Z -= cz; if (shape === 0) return Math.hypot(X, Z) - size;
    const ca = Math.cos(rot), sa = Math.sin(rot), u = ca * X + sa * Z, v = -sa * X + ca * Z;
    if (shape === 1) { const qu = Math.abs(u) - size, qv = Math.abs(v) - size; return Math.hypot(Math.max(qu, 0), Math.max(qv, 0)) + Math.min(Math.max(qu, qv), 0); }
    const uu = Math.max(-size, Math.min(size, u)); return Math.hypot(u - uu, v) - 0.5 * size;
  }
  const bisect = ok => { let lo = 0, hi = 1; for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (ok(mid)) hi = mid; else lo = mid; } return hi; };
  function coreX(p, zc) {       // object centre |x| at which it presses 1 mm into the arm's hard core
    return bisect(mid => { let mn = Infinity; for (let i = 0; i <= 1600; i++) { const z = L * i / 1600, r = radii[Math.min(Math.floor(z / SL), N - 1)]; mn = Math.min(mn, sdf(p.shape, p.size, p.rot, p.side * mid, zc, p.side * r, z)); } return mn > -0.001; });
  }
  function touchX(p, zc) {      // object centre x at first contact with the skin
    const rr = z => { const f = z / L * (N - 1), i = Math.min(N - 2, Math.floor(f)); return radii[i] + (radii[i + 1] - radii[i]) * (f - i) + HS; };
    return p.side * bisect(mid => { let mn = Infinity; for (let i = 0; i <= 800; i++) { const z = L * i / 800; mn = Math.min(mn, sdf(p.shape, p.size, p.rot, p.side * mid, zc, p.side * rr(z), z)); } return mn > 0; });
  }
  const SKX = new Float64Array(N * 2 * KP), SKZ = new Float64Array(N * 2 * KP);     // pressure points: [segment][side 0 = +x, 1 = -x][place]
  for (let k = 0; k < N; k++) for (let j = 0; j < KP; j++) { const a = (j + 0.5) / KP, rr = radii[k] + (radii[Math.min(k + 1, N - 1)] - radii[k]) * a; SKZ[(k * 2) * KP + j] = SKZ[(k * 2 + 1) * KP + j] = (k + a) * SL; SKX[(k * 2) * KP + j] = rr + HS; SKX[(k * 2 + 1) * KP + j] = -(rr + HS); }
  function sample(rnd) { const shape = Math.floor(rnd() * 3) % 3, size = 0.03 + 0.12 * rnd(), rot = rnd() * (shape === 1 ? Math.PI / 2 : Math.PI);
    return { shape, size, rot, seg: SEGS[Math.floor(rnd() * SEGS.length) % SEGS.length], along: 0.15 + 0.7 * rnd(), side: rnd() < 0.5 ? -1 : 1, depth: 0.004 + 0.021 * rnd() }; }
  // ---- the press: where the object's centre is at sense reading i (0 .. NT - 1), and what the skin reads there
  function press(p, rnd) {
    const zc = (p.seg + p.along) * SL, x0 = touchX(p, zc), light = Math.min(0.002 + 0.003 * (rnd ? rnd() : 0.5), 0.8 * p.depth), gauss = rnd ? () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(6.283185307 * rnd()) : () => 0;
    const xAt = i => { const t = (i + 1) * DTT; if (t < T_APP) return x0 + p.side * 0.08 * (1 - t / T_APP); if (t < T_APP + T_LIGHT) return x0 - p.side * light * (t - T_APP) / T_LIGHT; if (t < T_APP + T_LIGHT + T_LHOLD) return x0 - p.side * light;
      const u = t - T_APP - T_LIGHT - T_LHOLD; return x0 - p.side * (light + (p.depth - light) * Math.min(1, u / T_PRESS)); };
    const skin = i => { const xx = xAt(i), out = new Float64Array(N * 2 * KP); for (let q = 0; q < out.length; q++) { let pen = Math.max(0, -sdf(p.shape, p.size, p.rot, xx, zc, SKX[q], SKZ[q])); if (pen > 0) pen = Math.max(0, pen + NOISE * gauss()); out[q] = Math.log1p(1000 * pen); } return out; };
    return { zc, x0, xAt, skin, NT };
  }
  // ---- the touch school's brain
  const H = 48, sig = x => 1 / (1 + Math.exp(-x));
  function touchNew() { return { h: new Float64Array(N * H), t: 0 }; }
  function touchStep(B, skin) {            // one sense reading: every segment's cell hears its two neighbours, then updates
    const h = B.h, h2 = new Float64Array(N * H), nb = new Float64Array(2 * H), m = new Float64Array(H), x = new Float64Array(2 * KP + H), gi = new Float64Array(3 * H), gh = new Float64Array(3 * H);
    for (let k = 0; k < N; k++) {
      for (let i = 0; i < H; i++) { nb[i] = k > 0 ? h[(k - 1) * H + i] : 0; nb[H + i] = k < N - 1 ? h[(k + 1) * H + i] : 0; }
      for (let o = 0; o < H; o++) { let s = WT.msg_0_bias[o]; const w = o * 2 * H; for (let i = 0; i < 2 * H; i++) s += WT.msg_0_weight[w + i] * nb[i]; m[o] = Math.tanh(s); }
      for (let i = 0; i < 2 * KP; i++) x[i] = skin[k * 2 * KP + i]; for (let i = 0; i < H; i++) x[2 * KP + i] = m[i];
      for (let o = 0; o < 3 * H; o++) { let s = WT.cells_0_bias_ih[o], s2 = WT.cells_0_bias_hh[o]; const w = o * (2 * KP + H), w2 = o * H; for (let i = 0; i < 2 * KP + H; i++) s += WT.cells_0_weight_ih[w + i] * x[i]; for (let i = 0; i < H; i++) s2 += WT.cells_0_weight_hh[w2 + i] * h[k * H + i]; gi[o] = s; gh[o] = s2; }
      for (let i = 0; i < H; i++) { const r = sig(gi[i] + gh[i]), z = sig(gi[H + i] + gh[H + i]), nn = Math.tanh(gi[2 * H + i] + r * gh[2 * H + i]); h2[k * H + i] = (1 - z) * nn + z * h[k * H + i]; }
    }
    B.h = h2; B.t++;
  }
  function touchRead(B, withImage = true) {
    const h = B.h, w = [], lin = (W, b, x, no, ni, act) => { const out = new Float64Array(no); for (let o = 0; o < no; o++) { let s = b[o]; for (let i = 0; i < ni; i++) s += W[o * ni + i] * x[i]; out[o] = act ? Math.tanh(s) : s; } return out; };
    for (let k = 0; k < N; k++) w.push(lin(WT.where_weight, WT.where_bias, h.subarray(k * H, (k + 1) * H), 3, H, false));
    let mx = -Infinity, seg = 0; for (let k = 0; k < N; k++) if (w[k][0] > mx) { mx = w[k][0]; seg = k; }
    const att = w.map(v => Math.exp(v[0] - mx)), sa = att.reduce((a, b) => a + b, 0), pooled = new Float64Array(H); for (let k = 0; k < N; k++) for (let i = 0; i < H; i++) pooled[i] += att[k] / sa * h[k * H + i];
    const what = lin(WT.what_2_weight, WT.what_2_bias, lin(WT.what_0_weight, WT.what_0_bias, pooled, 64, H, true), 5, 64, false);
    const es = [0, 1, 2].map(c => Math.exp(what[c] - Math.max(what[0], what[1], what[2]))), se = es[0] + es[1] + es[2];
    const out = { seg, side: w[seg][2] > 0 ? 1 : -1, along: sig(w[seg][1]), att: att.map(a => a / sa), pshape: es.map(e => e / se), shape: es.indexOf(Math.max(...es)), size: Math.exp(what[3]), w, what };
    if (withImage) out.img = lin(WT.imag_2_weight, WT.imag_2_bias, lin(WT.imag_0_weight, WT.imag_0_bias, pooled, 128, H, true), 576, 128, false);   // logits, [across the arm (towards the object = +)][along the arm (down = +)], 36 cm square centred on the touch
    return out;
  }
  // ---- the world for the grab
  function world(p) {
    const zc = (p.seg + p.along) * SL, hx = coreX(p, zc), obj0 = [p.side * hx, BASEZ - zc], c = 'contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"';
    const f4 = v => v.toFixed(4); let geom;
    if (p.shape === 0) geom = `<geom name="obj" type="cylinder" size="${f4(p.size)} 0.05" euler="1.5708 0 0" mass="${MASS}" ${c}/>`;
    else if (p.shape === 1) geom = `<geom name="obj" type="box" size="${f4(p.size)} 0.05 ${f4(p.size)}" euler="0 ${f4(p.rot)} 0" mass="${MASS}" ${c}/>`;
    else { const ux = p.size * Math.cos(p.rot), uz = -p.size * Math.sin(p.rot); geom = `<geom name="obj" type="capsule" fromto="${f4(-ux)} 0 ${f4(-uz)} ${f4(ux)} 0 ${f4(uz)}" size="${f4(0.5 * p.size)}" mass="${MASS}" ${c}/>`; }
    const xml = FW.xml.replace('</worldbody>', `<body name="obj" pos="${obj0[0].toFixed(5)} 0 ${obj0[1].toFixed(5)}"><freejoint name="oj"/>${geom}</body></worldbody>`);
    const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m), bid = [], gid = [];
    for (let k = 0; k < N; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gid.push(mj.mj_name2id(m, 5, 'g' + k)); }
    const ob = mj.mj_name2id(m, 1, 'obj'), og = mj.mj_name2id(m, 5, 'obj'), jn = mj.mj_name2id(m, 3, 'oj'), qa = m.jnt_qposadr[jn], va = m.jnt_dofadr[jn];
    mj.mj_resetData(m, d); mj.mj_forward(m, d); const q0 = Array.from(d.qpos.subarray(qa, qa + 7));
    const W = { p, m, d, obj0, t: 0, nseg: 0, drops: [], nsegs: [], up: new Float64Array(N * 3), down: new Float64Array(N * 3) };
    W.heldByHand = () => { for (let i = 0; i < 7; i++) d.qpos[qa + i] = q0[i]; for (let i = 0; i < 6; i++) d.qvel[va + i] = 0; mj.mj_forward(m, d); };
    function contacts() {        // force felt by each segment, and which segments touch the object
      const touch = new Float64Array(N); const on = new Set();
      for (let i = 0; i < d.ncon; i++) { const cc = d.contact.get(i), g1 = cc.geom[0], g2 = cc.geom[1]; let f = 0; for (let k = 0; k < 2 * (cc.dim - 1); k++) f += d.efc_force[cc.efc_address + k];
        const k1 = gid.indexOf(g1), k2 = gid.indexOf(g2); if (k1 >= 0) touch[k1] += Math.abs(f); if (k2 >= 0) touch[k2] += Math.abs(f);
        if (g1 === og && k2 >= 0) on.add(k2); if (g2 === og && k1 >= 0) on.add(k1); if (cc.delete) cc.delete(); }
      return { touch, on };
    }
    W.points = () => { const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), b = bid[N - 1], R = d.xmat.subarray(9 * b, 9 * b + 9); P.push([d.xpos[3 * b] - R[2] * SL, d.xpos[3 * b + 2] - R[8] * SL]); return P; };
    W.obj = () => { const R = d.xmat.subarray(9 * ob, 9 * ob + 9); return { x: d.xpos[3 * ob], z: d.xpos[3 * ob + 2], ax: [R[0], R[6]], az: [R[2], R[8]] }; };   // centre and the object's own x and z axes in the side view
    // one control tick (0.02 s): the bend cell reads each segment's senses and the guess; the hand holds the object for the first TA seconds
    W.tick = function (G) {      // G: { seg, side } (the touch school's guess, or the truth), or null for no touch sense
      const own = new Float64Array(N * 6), ct = contacts(); let a = 0;
      for (let k = 0; k < N; k++) { a += d.qpos[k]; own[k * 6] = d.qpos[k] / JMAX; own[k * 6 + 1] = Math.tanh(d.qvel[k] / 5); own[k * 6 + 2] = Math.sin(a); own[k * 6 + 3] = Math.cos(a); own[k * 6 + 4] = d.ncon ? Math.tanh(ct.touch[k] / 5) : 0; }
      const up2 = new Float64Array(N * 3), down2 = new Float64Array(N * 3), X = new Float64Array(16), hid = new Float64Array(16), zend = G ? (G.seg + 1) * SL : 0;
      for (let k = 0; k < N; k++) { for (let i = 0; i < 6; i++) X[i] = own[k * 6 + i]; for (let i = 0; i < 3; i++) { X[6 + i] = k > 0 ? W.down[(k - 1) * 3 + i] : 0; X[9 + i] = k < N - 1 ? W.up[(k + 1) * 3 + i] : 0; }
        X[12] = G ? (k * SL - zend) / REACH : 0; X[13] = G ? G.side : 0; X[14] = G ? SL / 0.2 : 0; X[15] = 1;
        for (let o = 0; o < 16; o++) { let s = WB.l1_bias[o]; for (let i = 0; i < 16; i++) s += WB.l1_weight[o * 16 + i] * X[i]; hid[o] = Math.tanh(s); }
        const o8 = new Float64Array(8); for (let o = 0; o < 8; o++) { let s = WB.l2_bias[o]; for (let i = 0; i < 16; i++) s += WB.l2_weight[o * 16 + i] * hid[i]; o8[o] = Math.tanh(s); }
        d.ctrl[k] = (o8[0] + 1) / 2; d.ctrl[N + k] = (o8[1] + 1) / 2; d.ctrl[2 * N + k] = 0; for (let i = 0; i < 3; i++) { up2[k * 3 + i] = o8[2 + i]; down2[k * 3 + i] = o8[5 + i]; } }
      W.up = up2; W.down = down2; resist(m,d); for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
      const na = Math.round(TA / DTT);
      if (W.t < na) W.heldByHand(); else { const c2 = contacts(); W.nseg = c2.on.size; W.drops.push(obj0[1] - d.xpos[3 * ob + 2]); W.nsegs.push(c2.on.size); }
      W.t++; return W.t >= na + Math.round(TB / DTT);
    };
    W.verdict = () => { const D = W.drops, S2 = W.nsegs, nb = D.length, last = D[nb - 1]; let te = 0; for (let i = Math.max(0, nb - 10); i < nb; i++) te = Math.max(te, S2[i]);
      return { held: last < 0.10 && te > 0, caught: S2[nb - 1] > 0 && last < 0.5, launched: obj0[1] - Math.min(...D) > BASEZ + 0.1, drop: last }; };
    W.free = () => { try { d.delete(); m.delete(); } catch (e) {} };
    return W;
  }
  // ---- for a moving, curved arm (the four-arm game): the same two cells, used through three operations, nothing retrained
  // skinOf: what the 16 pressure points of every segment read for one object, on the arm as it lies now. P: the joints and the tip (N + 1
  // points); dist(x, z): the object's signed distance. Side + is the side that is +x on a hanging arm.
  function skinOf(P, dist) { const out = new Float64Array(N * 2 * KP); let any = false;
    for (let k = 0; k < N; k++) { const dx = P[k + 1][0] - P[k][0], dz = P[k + 1][1] - P[k][1], l = Math.hypot(dx, dz) || 1, ax = [dx / l, dz / l], lat = [-ax[1], ax[0]];
      for (let j = 0; j < KP; j++) { const a = (j + 0.5) / KP, rr = radii[k] + (radii[Math.min(k + 1, N - 1)] - radii[k]) * a + HS, cx = P[k][0] + dx * a, cz = P[k][1] + dz * a;
        for (let sd = 0; sd < 2; sd++) { const sg = sd ? -1 : 1, pen = Math.max(0, -dist(cx + sg * lat[0] * rr, cz + sg * lat[1] * rr)); if (pen > 0) { out[(k * 2 + sd) * KP + j] = Math.log1p(1000 * pen); any = true; } } } }
    return any ? out : null; }
  // replay: ONE skin reading played to the touch cells as if it were a whole trained press (20 quiet readings, then that reading held).
  // Read live, the cells know the side only after 0.4-0.8 s of contact; replayed, a reading taken 0.06 s after first contact gives the
  // side in 96% and the segment within one in 97% (300 test touches).
  let QUIET = null;
  function replay(skin, hold = 70) { if (!QUIET) { const B0 = touchNew(), z = new Float64Array(N * 2 * KP); for (let t = 0; t < 20; t++) touchStep(B0, z); QUIET = B0.h; }
    const B = { h: Float64Array.from(QUIET), t: 20 }; for (let t = 0; t < hold; t++) touchStep(B, skin); return touchRead(B, false); }
  // bendStep: the bend cell on every segment. own: N x 6 senses (angle / 1.2, tanh(speed / 5), sin and cos of the angle from the arm's
  // rest heading, tanh(force / 5), 0); G: { seg, side } or null; st: { up, down } messages. Returns the two muscle commands per segment.
  function bendStep(own, G, st) { const up2 = new Float64Array(N * 3), down2 = new Float64Array(N * 3), X = new Float64Array(16), hid = new Float64Array(16), zend = G ? (G.seg + 1) * SL : 0, aR = new Float64Array(N), aL = new Float64Array(N);
    for (let k = 0; k < N; k++) { for (let i = 0; i < 6; i++) X[i] = own[k * 6 + i]; for (let i = 0; i < 3; i++) { X[6 + i] = k > 0 ? st.down[(k - 1) * 3 + i] : 0; X[9 + i] = k < N - 1 ? st.up[(k + 1) * 3 + i] : 0; }
      X[12] = G ? (k * SL - zend) / REACH : 0; X[13] = G ? G.side : 0; X[14] = G ? SL / 0.2 : 0; X[15] = 1;
      for (let o = 0; o < 16; o++) { let v = WB.l1_bias[o]; for (let i = 0; i < 16; i++) v += WB.l1_weight[o * 16 + i] * X[i]; hid[o] = Math.tanh(v); }
      const o8 = new Float64Array(8); for (let o = 0; o < 8; o++) { let v = WB.l2_bias[o]; for (let i = 0; i < 16; i++) v += WB.l2_weight[o * 16 + i] * hid[i]; o8[o] = Math.tanh(v); }
      aR[k] = (o8[0] + 1) / 2; aL[k] = (o8[1] + 1) / 2; for (let i = 0; i < 3; i++) { up2[k * 3 + i] = o8[2 + i]; down2[k * 3 + i] = o8[5 + i]; } }
    st.up = up2; st.down = down2; return { aR, aL }; }
  return { N, SL, L, BASEZ, NT, TA, TB, DTT, SHAPES, SEGS, radii, sdf, sample, press, touchNew, touchStep, touchRead, world, SKX, SKZ, KP, HS, skinOf, replay, bendStep };
}

var KINDS_H = [
  { k: 'small', geom: 'type="sphere" size="0.03"', mass: 0.04, pts: 1, r: 0.03, w: 3 },
  { k: 'ball', geom: 'type="sphere" size="0.05"', mass: 0.1, pts: 1, r: 0.05, w: 3 },
  { k: 'big', geom: 'type="sphere" size="0.12"', mass: 0.6, pts: 3, r: 0.12, w: 2 },
  { k: 'rod', geom: 'type="capsule" fromto="0 0 -0.25 0 0 0.25" size="0.025"', mass: 0.15, pts: 2, r: 0.025, half: 0.25, w: 2 },
  { k: 'box', geom: 'type="box" size="0.06 0.06 0.06"', mass: 0.2, pts: 2, r: 0.06, w: 2 }];
var WATER_RHO_H = { small: 920, ball: 1000, big: 1080, rod: 950, box: 1120 };
// Four arms from holes in the back wall, one mouth in the centre (owner, 2026-12-06: "come out of holes in the back", "feed a mouth at the
// center", "360 turn around their hole with a modified muscle (modified by operations, no full training)", "shouldn't be able to entangle").
// The arms lie at separate depths: they do not collide with each other, so they cannot knot. Everything else is the two-arm world.
// Operations on the learned reach cell and its root muscle (opts.ops, nothing is trained):
//   reflect   for a target on the cell's other side the same numbers are used mirrored: angle, speed and sideways error negated, the two
//             muscles swapped (the cell was trained to curl one way only)
//   anchor    the root joint has no limit and its muscle re-anchors: the rest angle of the pair creeps after the joint (RATE per second),
//             and the cell is told the root angle from that rest. The arm can so face any way round its hole.
function makeHoles(mj, R, n, opts = {}) {
  const L = 1.6, BASEZ = 2.2, TICK = 10, sl = L / n;
  const POOL = []; if (opts.shapes) { for (const kd of KINDS_H) for (let c = 0; c < 3; c++) POOL.push(kd); } else for (let c = 0; c < R.K; c++) POOL.push(KINDS_H[1]);
  const K = POOL.length;
  const SPEC = opts.armSpec || (opts.arms || [-0.6, 0.6]).map(x => ({ x, z: BASEZ, up: false })), ARMX = SPEC.map(a => a.x), NA = SPEC.length, MOUTH = opts.mouth || (NA === 1 ? [0.75, 1.45] : [0, 1.5]);
  const STREAMX = 2.0, LOSTR = 1.6, FADE = 10, CARRYMAX = 300, OPS = opts.ops || { reflect: true, anchor: true }, RATE = opts.rate || 2, FLH = opts.feel || null, TOUCH = FLH ? (opts.touch || 'feel') : 'reflex', RLIKE = TOUCH === 'reflex' || TOUCH === 'wrap';   // TOUCH: 'reflex' (outer suckers on at first contact, as before) | 'feel' (touch cells + bend cell, suckers only where it feels the object) | 'hook' (the same, no suckers at all) | 'wrap' (the reflex suckers as before, and the touch cells + bend cell curl the arm below the touch round the object)
  // ---------- model: copy the one-arm tentacle per arm, renamed and moved; arms collide with each other, not with themselves ----------
  const X = R.xml['musc24_' + n], t0 = X.indexOf('<body name="base"'), t1 = X.indexOf('<body name="f0"'), a0 = X.indexOf('<actuator>') + 10, a1 = X.indexOf('</actuator>');
  const tent = X.slice(t0, t1), act = X.slice(a0, a1);
  let trees = '', acts = '';
  for (let a = 0; a < NA; a++) {
    const p = 'ABCD'[a];
    const dm0 = Math.hypot(MOUTH[0] - SPEC[a].x, MOUTH[1] - SPEC[a].z) || 1, ang0 = Math.atan2(-(MOUTH[0] - SPEC[a].x) / dm0, -(MOUTH[1] - SPEC[a].z) / dm0);   // at rest the arm points from its hole at the mouth
    let t = tent.replace(/name="(base|s\d+|j\d+|g\d+)"/g, `name="${p}$1"`).replace('pos="0 0 2.2"', `pos="${SPEC[a].x} 0 ${SPEC[a].z}" euler="0 ${ang0.toFixed(5)} 0"`);
    if (OPS.anchor) t = t.replace('range="-1.2 1.2" limited="true"', 'limited="false"');      // the root joint turns freely (the first joint in the copy)
    // separate depths: every arm keeps bits 1 / 2, so arms meet food, roof and floor but never each other
    if (opts.water) t = t.replace(/<body name="(\w?s\d+)" pos/g, '<body name="$1" gravcomp="1" pos');
    trees += t;
    acts += act.replace(/name="(mR\d+|mL\d+|a\d+)"/g, `name="${p}$1"`).replace(/joint="(j\d+)"/g, `joint="${p}$1"`).replace(/body="(s\d+)"/g, `body="${p}$1"`);
  }
  let xml = X.slice(0, t0) + trees + X.slice(t1, a0) + acts + X.slice(a1);
  xml = xml.replace('<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>', '<geom name="ceiling" type="box" pos="0 0 2.31" size="10 10 0.05" contype="7" conaffinity="7" rgba="0.3 0.3 0.3 1"/><geom name="floor" type="plane" pos="0 0 0.4" size="10 10 0.1" contype="7" conaffinity="7" rgba="0.4 0.3 0.2 1"/>');   // balls hit the roof and a floor at 0.4 m (owner, 2026-12-05); before, the roof's bits let balls pass through
  if (opts.water) xml = xml.replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>');
  if (opts.shapes) { const i0 = xml.indexOf('<body name="f0"'), i1 = xml.indexOf('</worldbody>'); let objs = '';
    POOL.forEach((kd, i) => { objs += `<body name="f${i}" pos="${30 + i} 0 1.2" gravcomp="1"><joint name="fj${i}" type="free" damping="0.6"/><geom name="fg${i}" ${kd.geom} mass="${kd.mass}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001"/></body>`; });
    xml = xml.slice(0, i0) + objs + xml.slice(i1); }
  const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
  const fb = [], fg = [], fdof = [];
  for (let i = 0; i < K; i++) { fb.push(mj.mj_name2id(m, 1, 'f' + i)); fg.push(mj.mj_name2id(m, 5, 'fg' + i)); fdof.push(m.jnt_dofadr[mj.mj_name2id(m, 3, 'fj' + i)]); }
  const arms = [];
  for (let a = 0; a < NA; a++) {
    const p = 'ABCD'[a], A = { i: a, bid: [], gid: [], jid: [], dof: [], qa: [], piv: [SPEC[a].x, SPEC[a].z], up: !!SPEC[a].up, brain: SPEC[a].brain || 'hand', w: SPEC[a].w || 0, msgA: Array.from({ length: n }, () => [0, 0]), msgB: Array.from({ length: n }, () => [0, 0]), qref: 0, refl: false, G: null, bst: { up: new Float64Array(n * 3), down: new Float64Array(n * 3) }, held: -1, stage: 'reach', stageT: 0, grip: 0, carryCT: 0, job: -1, tgt: [ARMX[a], 1.2], P: [], suck: new Array(n).fill(0), touch: new Array(n).fill(0), act: null, catches: 0 };
    for (let k = 0; k < n; k++) {
      A.bid.push(mj.mj_name2id(m, 1, p + 's' + k)); A.gid.push(mj.mj_name2id(m, 5, p + 'g' + k)); const j = mj.mj_name2id(m, 3, p + 'j' + k);
      A.jid.push(j); A.dof.push(m.jnt_dofadr[j]); A.qa.push(m.jnt_qposadr[j]);
    }
    A.R = Array.from({ length: n }, (_, k) => 3 * n * a + k); A.Lm = A.R.map(r => r + n); A.S = A.R.map(r => r + 2 * n);   // actuators in file order: per arm R pulls, L pulls, suckers
    A.gear = A.R.map(r => m.actuator_gainprm[10 * r]); A.mk = A.R.map(r => -m.actuator_gainprm[10 * r + 1]); A.mc = A.R.map(r => -m.actuator_gainprm[10 * r + 2]); A.stiff = A.jid.map(j => m.jnt_stiffness[j]);
    for (let k = RLIKE ? n >> 1 : 0; k < n; k++) m.geom_contype[A.gid[k]] |= (4 << a);   // outer half also meets the ball this arm carries (its own bit: a carried ball is at its carrier's depth)
    arms.push(A);
  }
  const gArm = new Map(); arms.forEach(A => A.gid.forEach((g, k) => gArm.set(g, [A.i, k])));
  const S = { water: !!opts.water, cell: opts.cell || null, kpost: 0.03, points: 0, eatenBy: {}, touchStat: { n: 0, side: 0, near: 0, exact: 0, noskin: 0 }, touchMode: TOUCH, kinds: KINDS_H, n, m, d, t: 0, arms, ball: [], eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, MOUTH, policy: opts.policy || 'claim', kp: 40, kd: 10, cc: 0.2, lead: 0.4, decideEvery: 25, horizon: 50, imagSteps: 0, lostAt: null, lostT: -9 };
  for (let i = 0; i < K; i++) S.ball.push({ on: false, x: 30 + i, z: 1.2, flow: 0, touched: false, tt: 0, noCatch: 0, kind: POOL[i].k, r: POOL[i].r, half: POOL[i].half || 0, pts: POOL[i].pts, ax: [0, 1] });
  function points(A) { const P = A.bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), lb = A.bid[n - 1]; P.push([d.xpos[3 * lb] - d.xmat[9 * lb + 2] * sl, d.xpos[3 * lb + 2] - d.xmat[9 * lb + 8] * sl]); return P; }
  function sense() {
    const segBall = arms.map(() => new Array(n).fill(-1)), touch = arms.map(() => new Array(n).fill(0)), ballTouch = new Array(K).fill(false); let clash = false;
    for (let i = 0; i < d.ncon; i++) {
      const c = d.contact.get(i), g1 = c.geom[0], g2 = c.geom[1]; let f = 0;
      for (let k = 0; k < 2 * (c.dim - 1); k++) f += d.efc_force[c.efc_address + k];
      const s1 = gArm.get(g1), s2 = gArm.get(g2), b1 = fg.indexOf(g1), b2 = fg.indexOf(g2);
      if (s1) touch[s1[0]][s1[1]] += Math.abs(f); if (s2) touch[s2[0]][s2[1]] += Math.abs(f);
      if (s1 && b2 >= 0) { ballTouch[b2] = true; segBall[s1[0]][s1[1]] = b2; } if (s2 && b1 >= 0) { ballTouch[b1] = true; segBall[s2[0]][s2[1]] = b1; }
      if (s1 && s2 && s1[0] !== s2[0]) clash = true;
      if (c.delete) c.delete();
    }
    return { segBall, touch, ballTouch, clash };
  }
  function ballDist(i) {      // signed distance to object i, for the skin
    const b = S.ball[i], f2 = fb[i], cx = d.xpos[3 * f2], cz = d.xpos[3 * f2 + 2], az = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]], ax = [az[1], -az[0]];
    return (x, z) => { const dx = x - cx, dz = z - cz; if (b.kind === 'rod') { const u = dx * az[0] + dz * az[1], uu = Math.max(-b.half, Math.min(b.half, u)); return Math.hypot(dx - uu * az[0], dz - uu * az[1]) - b.r; }
      if (b.kind === 'box') { const u = Math.abs(dx * ax[0] + dz * ax[1]) - 0.06, v = Math.abs(dx * az[0] + dz * az[1]) - 0.06; return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0); }
      return Math.hypot(dx, dz) - b.r; };
  }
  function feelIt(A, i, kc) {      // the arm has just touched object i at segment kc: one skin reading, replayed to the touch cells -> where and which side
    const P = A.P, b = S.ball[i], a = P[kc], c = P[kc + 1], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, lat = [-(c[1] - a[1]) / l, (c[0] - a[0]) / l], sideT = ((b.x - (a[0] + c[0]) / 2) * lat[0] + (b.z - (a[1] + c[1]) / 2) * lat[1]) > 0 ? 1 : -1;
    const sk = FLH.skinOf(P, ballDist(i)), T = S.touchStat; T.n++; let G;
    if (sk) { const r = FLH.replay(sk); G = { seg: r.seg, side: r.side }; T.side += G.side === sideT ? 1 : 0; T.near += Math.abs(G.seg - kc) <= 1 ? 1 : 0; T.exact += G.seg === kc ? 1 : 0; } else { G = { seg: kc, side: sideT }; T.noskin++; }
    G.seg = Math.min(n - 2, G.seg); return G;
  }
  function ballPos(i) { const b = fb[i]; return [d.xpos[3 * b], d.xpos[3 * b + 2]]; }
  function park(i) { if (opts.water) m.body_gravcomp[fb[i]] = 1; const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i]; d.qpos[a] = 30 + i; d.qpos[a + 1] = 0; d.qpos[a + 2] = 1.2; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0; S.ball[i].on = false; }
  S.dropBall = function (x, z, vx = 0, kind = null, ang = 0) {
    let i = S.ball.findIndex(b => !b.on && (!kind || b.kind === kind)); if (i < 0) return -1;
    const a = m.jnt_qposadr[m.body_jntadr[fb[i]]], v = fdof[i];
    d.qpos[a] = x; d.qpos[a + 1] = 0; d.qpos[a + 2] = z; d.qpos[a + 3] = Math.cos(ang / 2); d.qpos[a + 4] = 0; d.qpos[a + 5] = Math.sin(ang / 2); d.qpos[a + 6] = 0; for (let k = 0; k < 6; k++) d.qvel[v + k] = 0;
    if (opts.water) m.body_gravcomp[fb[i]] = 1000 / WATER_RHO_H[S.ball[i].kind];
    Object.assign(S.ball[i], { on: true, flow: vx, touched: false, x, z, noCatch: 0 }); mj.mj_forward(m, d); return i;
  };
  function ballBits() { for (let i = 0; i < K; i++) { const c = arms.find(A => A.held === i); m.geom_contype[fg[i]] = c ? 0 : 2; m.geom_conaffinity[fg[i]] = c ? (4 << c.i) : 1; } }
  const inReach = (A, b) => b.on && Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) < LOSTR;
  const heldBy = i => arms.some(A => A.held === i);
  // ---------- coordination ----------
  function nearestFor(A, exclude) {
    let best = -1, bd = 1e9; const tip = A.P[n] || A.piv;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!inReach(A, b) || heldBy(i) || exclude.has(i)) continue; const dd = Math.hypot(b.x - tip[0], b.z - tip[1]); if (dd < bd) { bd = dd; best = i; } }
    return best;
  }
  function claimJobs() {   // greedy by distance: the closest (arm, ball) pair first
    const free = arms.filter(A => A.held < 0), taken = new Set(), out = new Map(), pairs = [];
    for (const A of free) { const tip = A.P[n] || A.piv; for (let i = 0; i < K; i++) { const b = S.ball[i]; if (inReach(A, b) && !heldBy(i)) pairs.push([Math.hypot(b.x - tip[0], b.z - tip[1]), A.i, i]); } }
    pairs.sort((p, q) => p[0] - q[0]);
    for (const [, a, i] of pairs) if (!out.has(a) && !taken.has(i)) { out.set(a, i); taken.add(i); }
    for (const A of free) if (!out.has(A.i)) out.set(A.i, -1);
    return out;
  }
  function options(A) { const o = [-1]; for (let i = 0; i < K; i++) if (inReach(A, S.ball[i]) && !heldBy(i)) o.push(i); return o; }
  let IM = null;   // the imagination: a second copy of the same world
  function imagine(jobs, ghost = -1) {   // play the world forward with these jobs fixed; return the predicted score
    if (!IM) IM = makeHoles(mj, R, n, { ...opts, policy: 'fixed', imagination: true });
    IM.copyFrom(S); for (const A of IM.arms) A.job = jobs.has(A.i) ? jobs.get(A.i) : A.job; IM.setGhost(ghost);
    const c0 = IM.arms.map(A => A.catches);
    for (let s = 0; s < S.horizon; s++) IM.step();
    S.imagSteps += S.horizon;
    let sc = 3 * IM.eaten - 2 * IM.lost - IM.clash / S.horizon * 5;
    for (const A of IM.arms) {
      if (A.i === ghost) continue;
      sc += A.catches - c0[A.i];
      if (A.held >= 0) { const b = IM.ball[A.held]; sc -= Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]); }
      else if (A.job >= 0 && IM.ball[A.job].on) { const b = IM.ball[A.job], tip = A.P[n]; sc -= Math.hypot(b.x - tip[0], b.z - tip[1]); }
      else sc -= 0.8;   // idle or its ball is gone: a flat cost, so waiting is not free
    }
    return sc;
  }
  function decide() {
    const free = arms.filter(A => A.held < 0);
    for (const A of free) if (A.job >= 0 && (!S.ball[A.job].on || heldBy(A.job) || !inReach(A, S.ball[A.job]))) { A.job = -1; S.needDecide = true; }
    if (S.policy === 'blind') { for (const A of free) A.job = nearestFor(A, new Set()); return; }
    if (S.policy === 'claim' || S.policy === 'fixed') { if (S.policy === 'claim') { const j = claimJobs(); for (const A of free) A.job = j.get(A.i); } return; }
    if (S.t - (S.lastDecide ?? -9) < S.decideEvery * TICK * 0.002 - 1e-9 && !S.needDecide) return;
    S.lastDecide = S.t; S.needDecide = false; if (!free.length) return;
    const base = claimJobs();   // what the others will do if nobody thinks: the claim rule
    if (S.policy === 'imagine' || S.policy === 'selfish') {   // each free arm plans alone; the other arm is played by its current job (or the claim rule's guess)
      const plan = new Map();
      for (const A of free) {
        let best = -1, bs = -1e9;
        for (const o of options(A)) { const j = new Map(); for (const B of arms) if (B !== A && B.held < 0) j.set(B.i, B.job >= 0 ? B.job : base.get(B.i)); j.set(A.i, o); const sc = imagine(j, S.policy === 'selfish' ? arms.find(B => B !== A)?.i ?? -1 : -1); if (sc > bs) { bs = sc; best = o; } }
        plan.set(A.i, best);
      }
      for (const A of free) A.job = plan.get(A.i);
    } else if (S.policy === 'central') {   // one brain tries every joint assignment of the free arms
      let combos = [new Map()];
      for (const A of free) { const nx = []; for (const c of combos) for (const o of options(A)) { const q = new Map(c); q.set(A.i, o); nx.push(q); } combos = nx; }
      let best = null, bs = -1e9; for (const c of combos) { const sc = imagine(c); if (sc > bs) { bs = sc; best = c; } }
      for (const A of free) A.job = best.get(A.i);
    }
  }
  // ---------- one control tick (0.02 s) ----------
  S.step = function () {
    for (const A of arms) A.P = points(A);
    const { segBall, touch, ballTouch, clash } = sense(); if (clash) S.clash++;
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (!b.on) continue; const p = ballPos(i); b.x = p[0]; b.z = p[1]; { const f2 = fb[i]; b.ax = [d.xmat[9 * f2 + 2], d.xmat[9 * f2 + 8]]; }
      if (Math.abs(p[0]) > 3 || p[1] < -0.5 || p[1] > 2.6) { park(i); continue; }
      if (ballTouch[i]) { b.flow = 0; b.touched = true; b.tt = S.t; }
      if (b.flow && Math.abs(b.x) > STREAMX) { park(i); S.passed++; }
      else if (b.touched && !heldBy(i) && arms.every(A => Math.hypot(b.x - A.piv[0], b.z - A.piv[1]) > LOSTR)) { S.lostAt = [b.x, b.z]; S.lostT = S.t; park(i); S.lost++; }
      else if (b.touched && !heldBy(i) && S.t - b.tt > FADE) { park(i); S.faded++; } }
    for (const A of arms) {   // catches and the carry ladder
      if (A.held >= 0 && !S.ball[A.held].on) A.held = -1;
      if (A.held < 0 && A.i !== S.ghost) { let hit = -1, kc = -1; for (let k = RLIKE ? n >> 1 : 2; k < n; k++) { const i = segBall[A.i][k]; if (i >= 0 && S.ball[i].on && !heldBy(i) && S.t >= S.ball[i].noCatch) { hit = i; kc = k; } }
        if (hit >= 0) { A.held = hit; A.stageT = 0; A.grip = 0; A.catches++; A.job = -1; if (TOUCH !== 'reflex') { A.G = feelIt(A, hit, kc); A.bst = { up: new Float64Array(n * 3), down: new Float64Array(n * 3) }; } } }
      if (A.held < 0) A.G = null;
      if (A.held < 0 && A.wasHeld) S.needDecide = true; A.wasHeld = A.held >= 0;
    }
    decide();
    for (const A of arms) {
      let reflex = false; const P = A.P;
      if (A.held >= 0) {
        const b = S.ball[A.held]; let still = false; for (let k = 0; k < n; k++) if (segBall[A.i][k] === A.held) still = true;
        A.grip = still ? 0 : A.grip + 1; const dm = Math.hypot(b.x - MOUTH[0], b.z - MOUTH[1]);
        if (A.grip > (RLIKE ? 25 : (opts.patience ?? 75))) { S.slipped = (S.slipped || 0) + 1; S.slipD = (S.slipD || 0) + dm; A.held = -1; A.stage = 'reach'; }
        else if (A.stageT > CARRYMAX) { b.noCatch = S.t + 3; A.held = -1; A.stage = 'reach'; S.dropped++; }
        else if (dm < 0.2 + b.r) { S.points += b.pts; S.eatenBy[b.kind] = (S.eatenBy[b.kind] || 0) + 1; park(A.held); A.held = -1; S.eaten++; A.stage = 'eat'; A.stageT = 0; }
        else { A.stage = 'mouth'; const tp = P[n]; let gx = tp[0] + MOUTH[0] - b.x, gz = tp[1] + MOUTH[1] - b.z; const r = Math.hypot(gx - A.piv[0], gz - A.piv[1]); if (r > 1.45) { gx = A.piv[0] + (gx - A.piv[0]) * 1.45 / r; gz = A.piv[1] + (gz - A.piv[1]) * 1.45 / r; } A.tgt = [gx, gz]; reflex = true; }
      }
      if (A.held < 0) {
        if (A.job >= 0 && S.ball[A.job].on) { const b = S.ball[A.job]; A.stage = A.stage === 'eat' && A.stageT < 40 ? 'eat' : 'reach'; A.tgt = [b.x + (b.flow || 0) * S.lead, b.z]; }
        else { A.stage = 'wait'; const ux = MOUTH[0] - A.piv[0], uz = MOUTH[1] - A.piv[1], ul = Math.hypot(ux, uz) || 1; const wa = opts.waitA ?? 0.6, wr = opts.waitR ?? 1.25, cw = Math.cos(wa), sw = Math.sin(wa); A.tgt = [A.piv[0] + wr * (ux * cw - uz * sw) / ul, A.piv[1] + wr * (ux * sw + uz * cw) / ul]; }   // waiting: stretched out loosely past one side of the mouth (all arms turned the same way, like a pinwheel)
      }
      A.stageT++;
      // hand-written brain: gravity comp + Jacobian-transpose spring + damping, turned into muscle pairs
      const closing = !RLIKE && A.held >= 0 && A.stageT <= (opts.closeT ?? 30);      // just touched: the part above the touch holds still while the hook closes
      const tgt = closing ? P[n] : A.tgt, tip = P[n], ex = tgt[0] - tip[0], ez = tgt[1] - tip[1]; let vx = 0, vz = 0; const Jx = [], Jz = [];
      for (let k = 0; k < n; k++) { const rx = tip[0] - P[k][0], rz = tip[1] - P[k][1]; Jx.push(rz); Jz.push(-rx); const v = d.qvel[A.dof[k]]; vx += rz * v; vz += -rx * v; }
      if (A.brain === 'cell' && S.cell) {   // the learned cell (trained hanging, in air); w blends in the eigen-mirrored copy
        const C = S.cell, x = new Float64Array(CELL_NIN), out = new Float64Array(CELL_NOUT), nA = [], nB = [], clip = u => Math.max(-1.5, Math.min(1.5, u));
        if (OPS.anchor) { const q0 = d.qpos[A.qa[0]]; A.qref += RATE * 0.02 * (q0 - A.qref); m.actuator_gainprm[10 * A.R[0]] = A.gear[0] + A.mk[0] * A.qref; m.actuator_gainprm[10 * A.Lm[0]] = A.gear[0] - A.mk[0] * A.qref; m.qpos_spring[A.qa[0]] = A.qref; }   // the root muscle re-anchors
        if (OPS.reflect) { const b0 = A.bid[0], ax0 = [-d.xmat[9 * b0 + 2], -d.xmat[9 * b0 + 8]], e0 = -((tgt[0] - P[0][0]) * -ax0[1] + (tgt[1] - P[0][1]) * ax0[0]); if (A.refl ? e0 > 0.1 : e0 < -0.1) A.refl = !A.refl; }   // which side of the root's heading the target lies on
        for (let k = 0; k < n; k++) {
          const b2 = A.bid[k], ax = [-d.xmat[9 * b2 + 2], -d.xmat[9 * b2 + 8]], lat = [-ax[1], ax[0]], eAx = ex * ax[0] + ez * ax[1], eLat = ex * lat[0] + ez * lat[1];
          const q0 = d.qpos[A.qa[k]] - (k === 0 ? A.qref : 0), v0 = d.qvel[A.dof[k]], pa = k > 0 ? A.msgA[k - 1] : [0, 0], na = k < n - 1 ? A.msgA[k + 1] : [0, 0], rf = A.refl ? -1 : 1;
          x[0] = rf * q0; x[1] = rf * v0 * 0.2; x[2] = rf * clip(eLat * 2); x[3] = clip(eAx * 2); x[4] = A.held >= 0 && A.G ? Math.min(1, k / Math.max(1, A.G.seg)) : k / (n - 1); x[5] = pa[0]; x[6] = pa[1]; x[7] = na[0]; x[8] = na[1]; x[9] = 1; x[10] = 0;
          cellNet(C.p, x, out, C.v, 1); let aR = 1 / (1 + Math.exp(-out[A.refl ? 1 : 0])), aL = 1 / (1 + Math.exp(-out[A.refl ? 0 : 1])); nA.push([Math.tanh(out[2]), Math.tanh(out[3])]);
          if (A.w > 0) { const pb = k > 0 ? A.msgB[k - 1] : [0, 0], nb = k < n - 1 ? A.msgB[k + 1] : [0, 0]; x[5] = pb[0]; x[6] = pb[1]; x[7] = nb[0]; x[8] = nb[1];
            cellNet(C.p, x, out, C.v, -1); nB.push([Math.tanh(out[2]), Math.tanh(out[3])]); aR = (1 - A.w) * aR + A.w / (1 + Math.exp(-out[0])); aL = (1 - A.w) * aL + A.w / (1 + Math.exp(-out[1])); } else nB.push([0, 0]);
          d.ctrl[A.R[k]] = aR; d.ctrl[A.Lm[k]] = aL; A.suck[k] = (reflex || (opts.armed && A.held < 0 && A.job >= 0)) && k >= (opts.armed ? 2 : n >> 1) ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];   // armed: the suckers are already on while it reaches, so the first touch can stick
        }
        A.msgA = nA; A.msgB = nB;
        if (A.held >= 0 && A.G) {      // it holds something it has felt: below the touch the bend cell takes the muscles (a hook towards the touched side); above it the reach cell carries
          const own = new Float64Array(n * 6); let ar = -A.qref; for (let k = 0; k < n; k++) { const q = d.qpos[A.qa[k]]; ar += q; own[k * 6] = (k === 0 ? q - A.qref : q) / 1.2; own[k * 6 + 1] = Math.tanh(d.qvel[A.dof[k]] / 5); own[k * 6 + 2] = Math.sin(ar); own[k * 6 + 3] = Math.cos(ar); own[k * 6 + 4] = Math.tanh(touch[A.i][k] / 5); }
          const B = FLH.bendStep(own, A.G, A.bst);
          for (let k = 0; k < n; k++) { if (k > A.G.seg) { d.ctrl[A.R[k]] = B.aR[k]; d.ctrl[A.Lm[k]] = B.aL[k]; } A.suck[k] = (TOUCH === 'feel' && Math.abs(k - A.G.seg) <= 1) || (TOUCH === 'wrap' && k >= n >> 1) ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k]; }
        }
      } else
      for (let k = 0; k < n; k++) {
        const q0 = d.qpos[A.qa[k]], v0 = d.qvel[A.dof[k]];
        const tau = Math.max(-A.gear[k], Math.min(A.gear[k], d.qfrc_bias[A.dof[k]] - d.qfrc_gravcomp[A.dof[k]] + A.stiff[k] * q0 + A.gear[k] * (S.kp * (Jx[k] * ex + Jz[k] * ez) - S.kd * (Jx[k] * vx + Jz[k] * vz)) / L - S.kpost * A.gear[k] * q0));
        let sg = S.cc, dl = 0; for (let it = 0; it < 2; it++) { dl = (tau + A.mk[k] * sg * q0 + A.mc[k] * sg * v0) / A.gear[k]; if (Math.abs(dl) > sg) sg = Math.min(1, Math.abs(dl)); }
        d.ctrl[A.R[k]] = Math.max(0, Math.min(1, (sg + dl) / 2)); d.ctrl[A.Lm[k]] = Math.max(0, Math.min(1, (sg - dl) / 2));
        A.suck[k] = reflex && k >= n >> 1 ? 1 : 0; d.ctrl[A.S[k]] = A.suck[k];
      }
      A.act = Array.from({ length: n }, (_, k) => [d.ctrl[A.R[k]], d.ctrl[A.Lm[k]]]); A.touch = touch[A.i];
    }
    ballBits();
    for (let i = 0; i < K; i++) { const b = S.ball[i]; if (b.on && b.flow) { const v = fdof[i]; d.qvel[v] = b.flow; if (!opts.water) for (let k = 1; k < 6; k++) d.qvel[v + k] = 0; else d.qvel[v + 1] = 0; } }
    resist(m,d); for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    S.t += TICK * 0.002; for (const A of arms) A.P = points(A);
    return S;
  };
  S.copyFrom = function (O) {   // load another world's full state (the imagination does this before each "what if")
    for (let i = 0; i < m.nq; i++) d.qpos[i] = O.d.qpos[i]; for (let i = 0; i < m.nv; i++) d.qvel[i] = O.d.qvel[i]; for (let i = 0; i < m.nu; i++) d.ctrl[i] = O.d.ctrl[i];
    d.time = O.d.time; S.t = O.t;
    S.ball.forEach((b, i) => Object.assign(b, O.ball[i]));
    S.arms.forEach((A, a) => { const B = O.arms[a]; Object.assign(A, { held: B.held, stage: B.stage, stageT: B.stageT, grip: B.grip, job: B.job, tgt: B.tgt.slice(), catches: 0 }); });
    Object.assign(S, { eaten: 0, lost: 0, passed: 0, faded: 0, dropped: 0, clash: 0, kp: O.kp, kd: O.kd, cc: O.cc, lead: O.lead });
    mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  };
  const gBits = arms.map(A => A.gid.map(g => [m.geom_contype[g], m.geom_conaffinity[g]]));
  S.ghost = -1;
  S.setGhost = function (gh) {   // an arm that is in the world but not in this imagination: no collisions, no catches
    if (gh === S.ghost) return; S.ghost = gh;
    arms.forEach((A, a) => A.gid.forEach((g, k) => { m.geom_contype[g] = a === gh ? 0 : gBits[a][k][0]; m.geom_conaffinity[g] = a === gh ? 0 : gBits[a][k][1]; }));
    if (gh >= 0 && arms[gh].held >= 0) arms[gh].held = -1;
  };
  S.free = function () { try { if (IM) IM.free(); d.delete(); m.delete(); } catch (e) {} };
  mj.mj_forward(m, d); for (const A of arms) A.P = points(A);
  return S;
}

const CELL = {"p": [-0.867615, -5.67204, -5.19162, -7.169088, 16.089932, 0.171088, 10.768106, 13.883022, -10.743648, -5.89742, -3.255846, 6.783826, 7.722502, -0.493319, 9.693402, -7.068151, 2.412708, -2.04666, -1.491654, -3.685736, 3.718267, -2.841391, -11.449877, 17.752115, 7.634166, -7.727557, -0.69126, 8.191362, -1.593094, 1.958917, -4.119452, 10.728762, 1.805342, -1.044812, 11.33864, -1.875035, -11.219297, 4.691169, 0.103693, -1.402345, -5.136784, -2.647234, 1.7125, 5.504407, 9.769426, -5.679106, -9.782083, 12.485928, -4.529678, 6.052202, 2.95652, -7.170617, 8.055641, -15.154465, 11.301396, -0.162631, -9.033755, -8.522427, -4.274858, -2.222417, 19.923113, 4.973349, -0.949874, -4.065532, 4.678653, -0.754568, -4.784816, 5.227989, 6.096679, 1.726878, -4.499607, 5.745323, -0.735969, 2.75976, -1.950741, 1.745059, 2.406516, 5.281411, -4.267671, -8.15726, 3.337383, -2.225713, 2.042143, 5.836058, -0.406491, -12.892302, -1.153258, 12.761923, -0.885415, 4.551068, 0.378556, -6.454507, -4.275353, -14.69984, 9.442785, -0.63683, 6.214628, -1.964216, 3.493194, -9.560398, 1.118675, -8.270997, 5.382672, -10.611214, -1.042506, 9.863264, 1.3094, -2.259276, 7.679111, 1.627363, 5.164406, -5.263188, -22.458591, -7.767548, 4.813365, 1.399034, -0.756527, -0.297871, -2.962692, -0.248345, -1.411983, -8.774323, 5.514559, -7.984861, -1.589405, -4.210469, 1.21662, 4.369346, -2.283796, 6.372351, -2.112103, 11.146906, 5.300397, -3.011784, -5.616035, 5.650885, -4.114326, 2.826924, 1.949313, 9.881601, 4.624565, 15.478728, -0.409942, -2.707091, -8.828013, -7.202663, -4.099861, 5.684259, 2.505744, -5.089063, -2.354585, 4.676638, -4.921738, 5.491884, 5.514862, 2.090343, -9.052368, 6.617403, 1.54222, 1.178597, 1.051018, 0.571273, 7.776249, -7.37171, 0.829443, -1.057236, -6.132338, 8.686368, -5.510772, -0.632794, 1.064588, 5.121694, -6.330254, -10.398127, -3.719875, -2.33156, -1.641823, 8.636793, -4.121002, -0.060018, -8.862064, -6.358123, -0.512911, 6.360614, -2.731701, 5.45684, 4.344378, 0.904464, 0.915976, 1.326764, -2.089186, 7.660903, 3.850707, 3.081531, -7.830134, -2.426183], "v": [-0.05125, 0.540284, 0.214975, -0.135033, -0.095801, 0.040614, 0.310557, -0.478424, 0.174857, -0.140741, -0.457583, 0.212344]};   // mirror school, seed 2, 600 generations (curl-trained, hanging, in air) and its curl eigenvector
const $ = id => document.getElementById(id);
const cv = $('cave'), g = cv.getContext('2d'), W = cv.width, Hh = cv.height;
const X0 = -1.7, Z1 = 2.4, SC = W / 3.4;   // metres → pixels
const px = x => (x - X0) * SC, pz = z => (Z1 - z) * SC;
let game = 'feed', FLD = null, FL = null, feelSpeed = 1, grip = 'wrap', opRef = true, opAnc = true; const HOLES = [[-0.95, 1.9], [0.95, 1.9], [-0.95, 0.78], [0.95, 0.78]]; const FG = { sense: true, stat: { on: [0, 0, [0, 0, 0], [0, 0, 0]], off: [0, 0, [0, 0, 0], [0, 0, 0]] } };
let mj, R, S = null, T = null, n = 16, brain = 'hand', mouths = 1, speed = 0.3, slow = false, fast = false, train = true, selfC = true, dims = 2, medium = 'air', duo = false, wFloor = 0.25, acc = 0, last = 0, lastSpawn = -9, rngS = (Math.random() * 1e9) | 0, trail = [];
const PUN = 2; $('kPun').textContent = PUN;
const rnd = () => { rngS = (rngS * 1664525 + 1013904223) >>> 0; return rngS / 4294967296; };
function group(el, items, get, set) {
  el.innerHTML = '';
  for (const [k, label] of items) { const b = document.createElement('button'); b.textContent = label; b.setAttribute('aria-pressed', String(get() === k)); b.onclick = () => { set(k); group(el, items, get, set); }; el.appendChild(b); }
}
function newTuner() { T = makeTuner((rnd() * 1e9) | 0, PUN, 30); if (S) T.start(S); }
function build() {
  if (S) S.free();
  if (duo) S = makeHoles(mj, R, 16, { armSpec: HOLES.map(h => ({ x: h[0], z: h[1], brain: 'cell' })), water: true, shapes: true, policy: 'claim', mouth: [0, 1.33], cell: { p: Float64Array.from(CELL.p), v: CELL.v }, feel: FL, touch: FL ? grip : 'reflex', ops: { reflect: opRef, anchor: opAnc } });
  else if (dims === 3) S = makeSim3(mj, R, n, { limp: brain === 'limp', water: medium === 'water' });
  else { S = makeSim(mj, R, n, brain, 'hunt', 'musc24', { selfCollide: selfC, shapes: true, water: medium === 'water' }); S.kpost = 0.03; S.twoMouths = mouths === 2; }
  if (S.kick) S.kick((rnd() * 1e9) | 0); lastSpawn = -9; trail = [];
  if (!T) newTuner(); T.start(S); if (!train) Object.assign(S, T.champ);
}
function spawn() { const side = rnd() < 0.5 ? -1 : 1; if (duo) { const KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.7 + rnd() * 1.3, -side * speed, kd.k, rnd() * 6.28); } else if (dims === 3) { const KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, (rnd() * 2 - 1) * 0.8, 0.8 + rnd() * 1.1, -side * speed, kd.k, rnd() * 6.28); } else { const KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.8 + rnd() * 1.1, -side * speed, kd.k, rnd() * 6.28); } lastSpawn = S.t; }
group($('speeds'), [[0.15, 'Slow'], [0.3, 'Normal'], [0.5, 'Fast']], () => speed, k => { speed = k; for (const b of S.ball) if (b.on && b.flow) b.flow = Math.sign(b.flow) * k; });
group($('lens'), [[8, '8 segments'], [16, '16 segments']], () => n, k => { n = k; newTuner(); build(); });
group($('mouths'), [[1, 'One'], [2, 'Two (either side)']], () => mouths, k => { mouths = k; if (S) S.twoMouths = k === 2; });
group($('brains'), [['hand', 'Hand-written'], ['limp', 'Limp']], () => brain, k => { brain = k; build(); });
$('shake').onclick = () => { if (!S) return; for (let k = 0; k < (duo ? 64 : dims === 3 ? 2 * n : n); k++) S.d.qvel[k] += (rnd() * 2 - 1) * 4; };
group($('dims'), [[2, '2-D (side view)'], [3, '3-D (angled view, drag to turn)']], () => dims, k => { dims = k; newTuner(); build(); });
$('reset').onclick = () => build();
group($('media'), [['air', 'Air'], ['water', 'Water (buoyancy and drag)']], () => medium, k => { medium = k; newTuner(); build(); });
$('selfc').onclick = e => { selfC = !selfC; e.currentTarget.setAttribute('aria-pressed', String(selfC)); build(); };
$('slow').onclick = e => { slow = !slow; if (slow) { fast = false; $('fast').setAttribute('aria-pressed', 'false'); } e.currentTarget.setAttribute('aria-pressed', String(slow)); };
$('fast').onclick = e => { fast = !fast; if (fast) { slow = false; $('slow').setAttribute('aria-pressed', 'false'); } e.currentTarget.setAttribute('aria-pressed', String(fast)); };
$('tr').onclick = e => { train = !train; e.currentTarget.setAttribute('aria-pressed', String(train)); if (S) { if (train) T.start(S); else Object.assign(S, T.champ); } };
$('forget').onclick = () => { newTuner(); };
// ---------- drawing in the owner's pyrography style (docs/style/STYLE.md): pale wood, burnt sepia lines that wobble a little,
// outlined tubes with knots at the joints, stippled shading, short hatching (here: muscle effort), web-like threads ----------
const BURN = '#3a2210', BURN2 = 'rgba(58,34,16,', WOOD = '#ead6ab';
const hn = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
const BG = (() => {   // the board: wood colour, darker towards the edges, faint grain, a knot
  const c = document.createElement('canvas'); c.width = W; c.height = Hh; const q = c.getContext('2d');
  const gr = q.createRadialGradient(W * 0.5, Hh * 0.45, Hh * 0.2, W * 0.5, Hh * 0.5, W * 0.62); gr.addColorStop(0, '#efdcb2'); gr.addColorStop(1, '#d6b984'); q.fillStyle = gr; q.fillRect(0, 0, W, Hh);
  for (let i = 0; i < 90; i++) { const y0 = hn(i) * Hh, a = 0.03 + hn(i + 7) * 0.06; q.strokeStyle = `rgba(140,98,50,${a})`; q.lineWidth = 0.6 + hn(i + 3) * 1.4; q.beginPath();
    for (let x = -10; x <= W + 10; x += 20) { const y = y0 + Math.sin(x * 0.004 + i) * 6 + Math.sin(x * 0.013 + i * 3) * 2; x < 0 ? q.moveTo(x, y) : q.lineTo(x, y); } q.stroke(); }
  q.strokeStyle = 'rgba(120,80,40,.06)'; for (let r = 4; r < 26; r += 5) { q.beginPath(); q.ellipse(W * 0.83, Hh * 0.7, r * 2.2, r, 0.1, 0, 7); q.stroke(); }
  return c; })();
function wline(pts, w = 1.4, alpha = 0.9, seed = 1, ends = true) {   // a burnt line: slight wobble, darker dots where it ends
  if (pts.length < 2) return; g.strokeStyle = BURN2 + alpha + ')'; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
  pts.forEach((p, i) => { const j = (hn(seed * 31 + i) - 0.5) * 0.9; i ? g.lineTo(p[0] + j, p[1] - j) : g.moveTo(p[0], p[1]); }); g.stroke();
  if (ends) { g.fillStyle = BURN2 + Math.min(1, alpha + 0.1) + ')'; for (const p of [pts[0], pts[pts.length - 1]]) { g.beginPath(); g.arc(p[0], p[1], w * 0.9, 0, 7); g.fill(); } }
}
function dots(cx, cy, r, num, seed, dark = 0.75, lx = -0.6, ly = -0.8) {   // stippling inside a disc, denser away from the light (upper left)
  g.fillStyle = BURN2 + dark + ')';
  for (let j = 0; j < num; j++) { const a = hn(seed + j * 3.1) * 6.283, rr = Math.sqrt(hn(seed + j * 7.7)) * r, dx = Math.cos(a), dy = Math.sin(a), sh = -(dx * lx + dy * ly);
    if (hn(seed + j * 1.3) > 0.12 + 0.88 * Math.max(0, sh) * (rr / r)) continue; g.fillRect(cx + dx * rr, cy + dy * rr, 1.3, 1.3); }
}
function circleW(cx, cy, r, seed, w = 1.5) { const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * 6.283, rr = r * (1 + (hn(seed + (i % 24)) - 0.5) * 0.06); pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } wline(pts, w, 0.9, seed, false); }
function inkObj(b, x, y, sc, ax2) {   // one object at screen x, y; ax2 = its long axis on screen (rods)
  const seed = (b.kind || 'ball').length * 101 + (b.r * 1000 | 0);
  if (b.kind === 'rod') { const hx = ax2[0] * b.half * sc, hy = ax2[1] * b.half * sc, r = Math.max(3, b.r * sc), L2 = Math.hypot(hx, hy) || 1, nx = -hy / L2 * r, ny = hx / L2 * r;
    g.fillStyle = 'rgba(244,228,196,.9)'; g.beginPath(); g.moveTo(x + hx + nx, y + hy + ny); g.lineTo(x - hx + nx, y - hy + ny); g.arc(x - hx, y - hy, r, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI); g.lineTo(x + hx - nx, y + hy - ny); g.arc(x + hx, y + hy, r, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + Math.PI); g.fill();
    for (let j = 0; j < 40; j++) { const u = hn(seed + j) * 2 - 1, v = Math.sqrt(hn(seed + j * 5)); if (hn(seed + j * 9) > v) continue; g.fillStyle = BURN2 + '.7)'; g.fillRect(x + hx * u - nx * v, y + hy * u - ny * v, 1.2, 1.2); }
    wline([[x + hx + nx, y + hy + ny], [x - hx + nx, y - hy + ny]], 1.4, 0.9, seed); wline([[x + hx - nx, y + hy - ny], [x - hx - nx, y - hy - ny]], 1.4, 0.9, seed + 1);
    for (const s of [1, -1]) { g.strokeStyle = BURN2 + '.9)'; g.lineWidth = 1.4; g.beginPath(); g.arc(x + s * hx, y + s * hy, r, 0, 7); g.stroke(); }
    return; }
  const r = Math.max(3, b.r * sc);
  if (b.kind === 'box') { g.fillStyle = 'rgba(244,228,196,.92)'; g.fillRect(x - r, y - r, 2 * r, 2 * r);
    g.strokeStyle = BURN2 + '.55)'; g.lineWidth = 1; for (let i = 0; i < 2 * r; i += 4) { g.beginPath(); g.moveTo(x + r - 2, y - r + i); g.lineTo(x + r - 2 - Math.min(r * 0.5, 2 * r - i), y - r + i + Math.min(r * 0.5, 2 * r - i)); g.stroke(); }
    dots(x + r * 0.4, y + r * 0.4, r * 0.7, 30, seed);
    wline([[x - r, y - r], [x + r, y - r], [x + r, y + r], [x - r, y + r], [x - r, y - r]], 1.5, 0.9, seed);
    wline([[x - r, y - r], [x - r + 5, y - r - 5], [x + r + 5, y - r - 5], [x + r, y - r]], 1.1, 0.7, seed + 2, false); wline([[x + r + 5, y - r - 5], [x + r + 5, y + r - 5], [x + r, y + r]], 1.1, 0.7, seed + 3, false); return; }
  g.fillStyle = 'rgba(244,228,196,.92)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  dots(x, y, r, Math.round(16 + r * r * 1.1), seed);
  circleW(x, y, r, seed, b.kind === 'big' ? 1.8 : 1.4);
}
function tube(P, rad, opt = {}) {   // the tentacle: an outlined tube drawn as a smooth curve through its joints (owner, 2026-12-06: "render with curves instead of lines"), knots at the joints, stippled shadow side, hatching where a muscle pulls
  const N = P.length, SUB = 6, pt = i => i < 0 ? [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]] : i >= N ? [2 * P[N - 1][0] - P[N - 2][0], 2 * P[N - 1][1] - P[N - 2][1]] : P[i];
  const at = (k, u) => {      // the point a share u along segment k of the curve: [x, y, normal x, normal y, radius, tangent x, tangent y]
    const p0 = pt(k - 1), p1 = pt(k), p2 = pt(k + 1), p3 = pt(k + 2), o = [0, 0, 0, 0, 0, 0, 0];
    for (let c = 0; c < 2; c++) { const A = -p0[c] + p2[c], B = 2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c], C = -p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]; o[c] = 0.5 * (2 * p1[c] + A * u + B * u * u + C * u * u * u); o[5 + c] = 0.5 * (A + 2 * B * u + 3 * C * u * u); }
    const l = Math.hypot(o[5], o[6]) || 1; o[2] = -o[6] / l; o[3] = o[5] / l; o[4] = rad[k] + (rad[Math.min(N - 1, k + 1)] - rad[k]) * u; return o; };
  const Lft = [], Rgt = [];
  for (let k = 0; k < N - 1; k++) for (let j = 0; j < SUB + (k === N - 2 ? 1 : 0); j++) { const q = at(k, j / SUB); Lft.push([q[0] + q[2] * q[4], q[1] + q[3] * q[4]]); Rgt.push([q[0] - q[2] * q[4], q[1] - q[3] * q[4]]); }
  g.fillStyle = opt.fill || 'rgba(232,206,170,.95)'; g.beginPath(); Lft.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = Rgt.length - 1; i >= 0; i--) g.lineTo(Rgt[i][0], Rgt[i][1]); g.closePath(); g.fill();
  // stipple: the side facing away from the light (upper left) gets the dots
  for (let k = 0; k < N - 1; k++) { const mid = at(k, 0.5), shadeSide = (mid[2] * -0.6 + mid[3] * -0.8) > 0 ? -1 : 1;
    g.fillStyle = BURN2 + '.7)';
    for (let j = 0; j < 48; j++) { const u = hn(k * 97 + j), v = Math.pow(hn(k * 53 + j * 3), 0.6); if (hn(k * 11 + j * 7) > v) continue; const s = shadeSide * v * 0.95, q = at(k, u);
      g.fillRect(q[0] + q[2] * q[4] * s, q[1] + q[3] * q[4] * s, 1.25, 1.25); }
    { const cnt = 4; g.strokeStyle = BURN2 + '.35)'; g.lineWidth = 0.9;   // a light hatch along the shadow side, always
      for (let j = 0; j < cnt; j++) { const q = at(k, (j + 0.25) / cnt), ex = q[0] + q[2] * q[4] * shadeSide, ey = q[1] + q[3] * q[4] * shadeSide;
        g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - q[2] * q[4] * shadeSide * 0.4 + q[5] * 0.08, ey - q[3] * q[4] * shadeSide * 0.4 + q[6] * 0.08); g.stroke(); } }
    if (opt.act && opt.act[k]) {   // hatching: short burnt strokes from the edge of the pulling side, more when it pulls harder
      for (const [side, val] of [[1, opt.act[k][0]], [-1, opt.act[k][1]]]) { const cnt = Math.round(val * 6); g.strokeStyle = BURN2 + (0.35 + 0.5 * val) + ')'; g.lineWidth = 1;
        for (let j = 0; j < cnt; j++) { const q = at(k, (j + 0.5) / cnt), ex = q[0] + q[2] * q[4] * side, ey = q[1] + q[3] * q[4] * side;
          g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - q[2] * q[4] * side * 0.55 + q[5] * 0.04, ey - q[3] * q[4] * side * 0.55 + q[6] * 0.04); g.stroke(); } } }
  }
  wline(Lft, 1.6, 0.92, 11); wline(Rgt, 1.6, 0.92, 23);
  for (let i = 1; i < N - 1; i++) { const q = at(i, 0), a = [q[0] + q[2] * q[4], q[1] + q[3] * q[4]], b2 = [q[0] - q[2] * q[4], q[1] - q[3] * q[4]]; wline([a, [q[0] + q[5] * 0.03, q[1] + q[6] * 0.03], b2], 1, 0.45, 40 + i, false); g.fillStyle = BURN2 + '.9)'; g.beginPath(); g.arc(a[0], a[1], 1.6, 0, 7); g.arc(b2[0], b2[1], 1.6, 0, 7); g.fill(); }
  g.strokeStyle = BURN2 + '.92)'; g.lineWidth = 1.6; g.beginPath(); g.arc(P[N - 1][0], P[N - 1][1], rad[N - 1], 0, 7); g.stroke();
  if (opt.suck) for (let k = 0; k < N - 1; k++) { if (k < (N - 1) >> 1) continue; const q = at(k, 0.5), m = [q[0] - q[2] * q[4] * 0.55, q[1] - q[3] * q[4] * 0.55];
    g.strokeStyle = BURN2 + '.8)'; g.lineWidth = 1; g.beginPath(); g.arc(m[0], m[1], Math.max(1.6, q[4] * 0.28), 0, 7); g.stroke(); if (opt.suck[k]) { g.fillStyle = BURN2 + '.85)'; g.fill(); } }
}
const MAWS = new Map();
function mouthInk(x, y, sc, on, big = 1.2) {     // on: something is being carried to it; big: drawn size only (the eating circle stays 20 cm)
  const now = performance.now() / 1000, key = Math.round(x / 4) + ':' + Math.round(y / 4); let M = MAWS.get(key); if (!M) { M = { open: 0.3, bite: -9, eaten: S ? S.eaten : 0, t: now }; MAWS.set(key, M); if (MAWS.size > 12) MAWS.delete(MAWS.keys().next().value); }
  const dt = Math.min(0.1, Math.max(0, now - M.t)); M.t = now; if (S) { if (S.eaten > M.eaten) M.bite = now; M.eaten = S.eaten; }
  M.open += ((on ? 0.9 : 0.3) - M.open) * Math.min(1, dt * 5);                          // it opens wide while food is on its way
  const bt = now - M.bite; let op = M.open, sq = 1;                                     // the bite: snap shut in 0.1 s, spring open again with a wobble
  if (bt < 0.7) { if (bt < 0.1) { op = M.open * (1 - bt / 0.1); sq = 1 - 0.1 * bt / 0.1; } else { const u = bt - 0.1; op = M.open * Math.min(1, u / 0.25) * (1 + 0.3 * Math.sin(u * 16) * Math.exp(-u * 7)); sq = 0.9 + 0.1 * Math.min(1, u / 0.2); } }
  const R = 31 * sc * big * (1 + 0.035 * Math.sin(now * 1.7)) * sq, rin = R * 0.8, rth = R * (0.2 + 0.5 * op), rtip = Math.max(R * 0.05, rth - R * 0.24), seed = 600;
  const lipR = a => R * (1 + 0.05 * Math.sin(3 * a + 1) + 0.03 * Math.sin(7 * a + 2.3));
  // folds in the wall round it
  g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let i = 0; i < 36; i++) { const a = i / 36 * 6.283 + hn(i * 5 + 1) * 0.15, r1 = lipR(a) + 2, r2 = r1 + 4 + hn(i * 3 + 2) * 9 * sc; g.beginPath(); g.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.lineTo(x + Math.cos(a + 0.06) * r2, y + Math.sin(a + 0.06) * r2); g.stroke(); }
  // the lip
  const lip = []; for (let i = 0; i <= 44; i++) { const a = i / 44 * 6.283; lip.push([x + Math.cos(a) * lipR(a), y + Math.sin(a) * lipR(a)]); }
  g.fillStyle = '#e4c99c'; g.beginPath(); lip.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
  g.fillStyle = BURN2 + '.6)'; for (let j = 0; j < 70; j++) { const a = 0.2 + hn(j * 3.1 + seed) * 2.4, r = rin + (R - rin) * Math.pow(hn(j * 7.7 + seed), 0.7); g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r, 1.2, 1.2); }   // stipple on the lower right of the lip
  wline(lip, 1.8, 0.92, seed + 1, false);
  // gum and throat
  g.fillStyle = 'rgba(150,92,54,.6)'; g.beginPath(); g.arc(x, y, rin, 0, 7); g.fill();
  g.fillStyle = 'rgba(36,20,9,.95)'; g.beginPath(); g.arc(x, y, rth, 0, 7); g.fill();
  g.strokeStyle = 'rgba(120,70,40,.5)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, rth * 0.55, 0.4, 3.6); g.stroke();
  g.strokeStyle = BURN2 + '.8)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, rin, 0, 7); g.stroke();
  // a ring of teeth: long and short in turn, swaying a little; their tips meet when it bites
  const NT2 = 12; for (let i = 0; i < NT2; i++) { const a = i / NT2 * 6.283 + 0.05 * Math.sin(now * 0.9 + i * 1.3), hw = 0.17, long = i % 2 === 0, rt = long ? rtip : rin - (rin - rtip) * 0.62;
    g.fillStyle = '#f5e8c8'; g.strokeStyle = BURN2 + '.85)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x + Math.cos(a - hw) * rin, y + Math.sin(a - hw) * rin); g.quadraticCurveTo(x + Math.cos(a - hw * 0.25) * (rin + rt) / 2, y + Math.sin(a - hw * 0.25) * (rin + rt) / 2, x + Math.cos(a) * rt, y + Math.sin(a) * rt); g.quadraticCurveTo(x + Math.cos(a + hw * 0.25) * (rin + rt) / 2, y + Math.sin(a + hw * 0.25) * (rin + rt) / 2, x + Math.cos(a + hw) * rin, y + Math.sin(a + hw) * rin); g.closePath(); g.fill(); g.stroke(); }
  // crumbs fly out after a bite
  if (bt < 0.7) { g.fillStyle = BURN2 + (0.8 * (1 - bt / 0.7)).toFixed(2) + ')'; for (let j = 0; j < 7; j++) { const a = hn(j * 9.1 + Math.floor(M.bite * 10)) * 6.283, r = R * (0.5 + 2.2 * bt) * (0.7 + 0.6 * hn(j * 4.3)); g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r + 30 * bt * bt, 2.1 * sc, 0, 7); g.fill(); } }
  g.strokeStyle = BURN2 + (on ? '.6)' : '.22)'); g.setLineDash([2, 5]); g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, 0.2 * (sc * SC), 0, 7); g.stroke(); g.setLineDash([]);
}
function lostInk() {
  const age = S.t - S.lostT; if (!(age < 1.2 && S.lostAt)) return; const a = 1 - age / 1.2;
  const q = S.dims === 3 ? prj(S.lostAt) : [px(S.lostAt[0]), pz(S.lostAt[1])], x = Math.max(30, Math.min(W - 30, q[0])), y = Math.max(30, Math.min(Hh - 30, q[1]));
  g.strokeStyle = `rgba(140,40,15,${a})`; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 12 + 40 * age, 0, 7); g.stroke();
  g.fillStyle = `rgba(140,40,15,${a})`; g.font = '700 22px Georgia,serif'; g.fillText('−' + PUN, x + 14, y - 14);
}
function waterInk() {
  if (!S.water) return; const t = S.t;
  g.strokeStyle = BURN2 + '.09)'; g.lineWidth = 1; for (let i = 0; i < 10; i++) { const y0 = 60 + i * 52; g.beginPath(); for (let x = 0; x <= W; x += 16) { const y = y0 + Math.sin(x * 0.012 + t * 0.6 + i) * 5; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
  g.strokeStyle = BURN2 + '.35)'; for (let i = 0; i < 14; i++) { const x = hn(i * 5) * W + Math.sin(t * 1.3 + i) * 6, y = Hh - ((t * (18 + hn(i) * 22) + hn(i * 9) * Hh) % Hh), r = 1.5 + hn(i * 3) * 3; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
}
function caption(txt) { g.fillStyle = BURN2 + '.8)'; g.font = 'italic 14px Georgia,serif'; g.fillText(txt, 12, Hh - 12); }
// ----- 2-D: the side view
function draw() {
  g.drawImage(BG, 0, 0);
  // roof: a burnt edge with hatching above it
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  // floor: a burnt line with stipple under it
  const fz = pz(0.4); wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, fz + Math.sin(i * 2.3) * 1.5]), 1.8, 0.9, 9, false);
  g.fillStyle = BURN2 + '.45)'; for (let j = 0; j < 260; j++) { const x = hn(j * 3) * W, y = fz + 3 + Math.pow(hn(j * 7), 1.6) * (Hh - fz - 3); g.fillRect(x, y, 1.2, 1.2); }
  // reach: a thin thread
  g.strokeStyle = BURN2 + '.22)'; g.lineWidth = 1; g.setLineDash([3, 7]); g.beginPath(); g.arc(px(0), pz(2.2), 1.6 * SC, 0, Math.PI); g.stroke(); g.setLineDash([]);
  // the tip's trail, stippled
  g.fillStyle = BURN2 + '.25)'; trail.forEach((p, i) => { if (i % 2) return; g.fillRect(px(p[0]), pz(p[1]), 1.5, 1.5); });
  for (const M of (S.twoMouths ? S.MOUTHS : [S.MOUTHS[0]])) mouthInk(px(M[0]), pz(M[1]), 1, S.held >= 0 && M === S.MOUTH);
  // drifting objects leave smudged trails; then the objects
  for (const b of S.ball) if (b.on && b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 4; j++) wline([[px(b.x + dd * (b.r + 0.03 + j * 0.05)), pz(b.z) + (j - 1.5) * 3], [px(b.x + dd * (b.r + 0.06 + j * 0.05)), pz(b.z) + (j - 1.5) * 3]], 1.2, 0.45 - j * 0.08, 70 + j, false); }
  for (const b of S.ball) if (b.on) inkObj(b, px(b.x), pz(b.z), SC, [b.ax[0], -b.ax[1]]);
  // the tentacle
  const P = S.P.map(p => [px(p[0]), pz(p[1])]), rad = P.map((_, i) => (0.05 - 0.028 * i / S.n) * SC);
  tube(P, rad, { act: S.act, suck: S.suck });
  g.fillStyle = BURN; g.beginPath(); g.arc(P[0][0], P[0][1], 6, 0, 7); g.fill();
  if (S.stage === 'reach' || S.stage === 'mouth') { const tx = px(S.tgt[0]), tz = pz(S.tgt[1]); wline([[tx - 6, tz - 6], [tx + 6, tz + 6]], 1.6, 0.8, 91, false); wline([[tx + 6, tz - 6], [tx - 6, tz + 6]], 1.6, 0.8, 92, false); }
  waterInk(); lostInk();
  caption(`${S.water ? 'water · ' : ''}${brain === 'hand' ? 'hand-written brain' : 'limp'} · side view · ${S.n} segments${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''}`);
}
// ----- two arms: roof and floor, in water (learned cells)
function drawDuo() {
  g.drawImage(BG, 0, 0);
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  const fz = pz(0.4); wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, fz + Math.sin(i * 2.3) * 1.5]), 1.8, 0.9, 9, false);
  g.fillStyle = BURN2 + '.45)'; for (let j = 0; j < 260; j++) { const x = hn(j * 3) * W, y = fz + 3 + Math.pow(hn(j * 7), 1.6) * (Hh - fz - 3); g.fillRect(x, y, 1.2, 1.2); }
  mouthInk(px(S.MOUTH[0]), pz(S.MOUTH[1]), 1, S.arms.some(A => A.held >= 0));
  for (const b of S.ball) if (b.on && b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 4; j++) wline([[px(b.x + dd * (b.r + 0.03 + j * 0.05)), pz(b.z) + (j - 1.5) * 3], [px(b.x + dd * (b.r + 0.06 + j * 0.05)), pz(b.z) + (j - 1.5) * 3]], 1.2, 0.45 - j * 0.08, 70 + j, false); }
  for (const b of S.ball) if (b.on) inkObj(b, px(b.x), pz(b.z), SC, [b.ax[0], -b.ax[1]]);
  for (const A of S.arms) { const P = A.P.map(p => [px(p[0]), pz(p[1])]), rad = P.map((_, i) => (0.05 - 0.028 * i / S.n) * SC);
    tube(P, rad, { act: A.act, suck: A.suck }); g.fillStyle = BURN; g.beginPath(); g.arc(P[0][0], P[0][1], 6, 0, 7); g.fill();
    if (A.stage === 'reach' || A.stage === 'mouth') { const tx = px(A.tgt[0]), tz = pz(A.tgt[1]); wline([[tx - 5, tz - 5], [tx + 5, tz + 5]], 1.4, 0.7, 91, false); wline([[tx + 5, tz - 5], [tx - 5, tz + 5]], 1.4, 0.7, 92, false); } }
  waterInk(); lostInk();
  caption(`water · learned cells · roof arm original, floor arm w = ${S.arms[1].w.toFixed(2)} mirrored · 8 segments`);
}
// ----- 3-D: an angled room, drag to turn it
let yaw = -0.55; const EL = 0.42, SC3 = 205, CX = 480, CY = 566, cE = Math.cos(EL), sE = Math.sin(EL);
function prj(p) { const c = Math.cos(yaw), s = Math.sin(yaw), x = p[0] * c - p[1] * s, y = p[0] * s + p[1] * c; return [CX + SC3 * x, CY - SC3 * ((p[2] - 0.4) * cE + y * sE), y * cE - (p[2] - 0.4) * sE]; }
{ let drag = null; cv.addEventListener('pointerdown', e => { drag = e.clientX; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => { if (drag === null || dims !== 3) return; yaw += (e.clientX - drag) * 0.008 * (W / cv.clientWidth); drag = e.clientX; });
  cv.addEventListener('pointerup', () => { drag = null; }); cv.addEventListener('pointercancel', () => { drag = null; }); }
function thread(a, b, seed, alpha = 0.3) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 4 + hn(seed) * 4]; g.strokeStyle = BURN2 + alpha + ')'; g.lineWidth = 0.9; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(m[0], m[1], b[0], b[1]); g.stroke(); }
function draw3() {
  g.drawImage(BG, 0, 0);
  for (let i = -4; i <= 4; i++) { thread(prj([i * 0.5, -2, 0.4]), prj([i * 0.5, 2, 0.4]), i + 10); thread(prj([-2, i * 0.5, 0.4]), prj([2, i * 0.5, 0.4]), i + 30); }   // floor threads, like a web
  const rf = [[-2, -2], [2, -2], [2, 2], [-2, 2]].map(q => prj([q[0], q[1], 2.3])); for (let i = 0; i < 4; i++) thread(rf[i], rf[(i + 1) % 4], 50 + i, 0.4);
  const P3 = S.P, Pp = P3.map(prj);
  // stippled shadows on the floor
  g.fillStyle = BURN2 + '.4)'; for (let k = 0; k < P3.length - 1; k++) for (let j = 0; j < 10; j++) { const u = hn(k * 13 + j), p = [P3[k][0] + (P3[k + 1][0] - P3[k][0]) * u, P3[k][1] + (P3[k + 1][1] - P3[k][1]) * u, 0.4], q = prj(p); g.fillRect(q[0] + (hn(j * 5 + k) - 0.5) * 10, q[1] + (hn(j * 9 + k) - 0.5) * 5, 1.2, 1.2); }
  for (const b of S.ball) if (b.on) { const q = prj([b.x, b.y, 0.4]); g.fillStyle = BURN2 + '.4)'; for (let j = 0; j < 30; j++) { const a = hn(j * 3.3) * 6.283, r = Math.sqrt(hn(j * 7.1)); g.fillRect(q[0] + Math.cos(a) * r * (8 + b.r * 90), q[1] + Math.sin(a) * r * (3 + b.r * 40), 1.2, 1.2); } }
  // back to front: objects behind the arm, the arm, objects in front; the mouth by its depth
  const armZ = Pp.reduce((a, q) => a + q[2], 0) / Pp.length, items = [];
  const M = S.MOUTH, mq = prj(M); items.push({ z: mq[2], f: () => { const fq = prj([M[0], M[1], 0.4]); thread([mq[0], mq[1] + 15], fq, 77, 0.35); mouthInk(mq[0], mq[1], 0.85, S.held >= 0); } });
  for (const b of S.ball) if (b.on) { const q = prj([b.x, b.y, b.z]); items.push({ z: q[2], f: () => {
    const fq = prj([b.x, b.y, 0.4]); g.strokeStyle = BURN2 + '.3)'; g.lineWidth = 0.9; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(fq[0], fq[1]); g.stroke(); g.setLineDash([]);
    if (b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 3; j++) { const t1 = prj([b.x + dd * (b.r + 0.04 + j * 0.06), b.y, b.z]), t2 = prj([b.x + dd * (b.r + 0.08 + j * 0.06), b.y, b.z]); wline([[t1[0], t1[1] + (j - 1) * 3], [t2[0], t2[1] + (j - 1) * 3]], 1.1, 0.4 - j * 0.1, 80 + j, false); } }
    let ax2 = [1, 0]; if (b.kind === 'rod') { const e1 = prj([b.x + b.ax[0], b.y + b.ax[1], b.z + b.ax[2]]); ax2 = [(e1[0] - q[0]) / SC3, (e1[1] - q[1]) / SC3]; }
    inkObj(b, q[0], q[1], SC3, ax2); } }); }
  items.push({ z: armZ, f: () => { const rad = Pp.map((_, i) => (0.05 - 0.028 * i / S.n) * SC3); const act = S.act ? Array.from({ length: S.n }, (_, k) => { const a = S.act[2 * k], b = S.act[2 * k + 1]; return [Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }) : null;
    tube(Pp, rad, { act, suck: S.suck }); g.fillStyle = BURN; g.beginPath(); g.arc(Pp[0][0], Pp[0][1], 6, 0, 7); g.fill(); } });
  items.sort((p, q) => q.z - p.z).forEach(it => it.f());
  if (S.stage === 'reach' || S.stage === 'mouth') { const t3 = prj(S.tgt); wline([[t3[0] - 6, t3[1] - 6], [t3[0] + 6, t3[1] + 6]], 1.6, 0.8, 91, false); wline([[t3[0] + 6, t3[1] - 6], [t3[0] - 6, t3[1] + 6]], 1.6, 0.8, 92, false); }
  waterInk(); lostInk();
  caption(`${S.water ? 'water · ' : ''}${brain === 'hand' ? 'hand-written brain' : 'limp'} · 3-D, two hinges per joint · ${S.n} segments${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''} · drag to turn`);
}

// ----- feel, then grab: the game's steps (one call = 0.02 s) and its drawing
function feelNew() { const F = FG; if (F.W) { F.W.free(); F.W = null; } F.p = FL.sample(rnd); F.pr = FL.press(F.p, rnd); F.B = FL.touchNew(); F.i = 0; F.phase = 'press'; F.G = null; F.read = null; F.skin = null; F.verdict = null; F.show = 0; }
function feelTick() { const F = FG; if (!F.p) feelNew();
  if (F.phase === 'press') { F.skin = F.pr.skin(F.i); FL.touchStep(F.B, F.skin); F.i++; if (F.i % 3 === 0 || F.i >= FL.NT) F.read = FL.touchRead(F.B, true);
    if (F.i >= FL.NT) { F.G = F.sense ? { seg: F.read.seg, side: F.read.side } : null; F.W = FL.world(F.p); F.phase = 'grab'; } }
  else if (F.phase === 'grab') { if (F.W.tick(F.G)) { const v = F.verdict = F.W.verdict(), st = F.stat[F.sense ? 'on' : 'off']; st[0]++; st[1] += v.held ? 1 : 0; st[2][F.p.shape]++; st[3][F.p.shape] += v.held ? 1 : 0; F.phase = 'show'; F.show = 70; } }
  else { F.W.tick(F.G); if (--F.show <= 0) feelNew(); }
}
function feelObj(p, cx, cz, bx, bz, alpha = 1, M = null, sc = SC) {      // the pressed object at world (cx, cz); bx, bz = its own x and z axes in the side view; M: another world-to-picture mapping (the inset)
  const seed = 400 + p.shape * 37 + (p.size * 1000 | 0), X = (u, w) => { const x = cx + u * bx[0] + w * bz[0], z = cz + u * bx[1] + w * bz[1]; return M ? M(x, z) : [px(x), pz(z)]; }; let pts = [];
  if (p.shape === 0) { for (let i = 0; i <= 28; i++) { const a = i / 28 * 6.2832; pts.push(X(p.size * Math.cos(a), p.size * Math.sin(a))); } }
  else if (p.shape === 1) { const c = Math.cos(p.rot), s2 = Math.sin(p.rot), ex = [c, -s2], ez = [s2, c], Q = (a, b) => X(p.size * (a * ex[0] + b * ez[0]), p.size * (a * ex[1] + b * ez[1])); pts = [Q(1, 1), Q(-1, 1), Q(-1, -1), Q(1, -1), Q(1, 1)]; }
  else { const ux = p.size * Math.cos(p.rot), uz = -p.size * Math.sin(p.rot), L2 = Math.hypot(ux, uz) || 1, nx = -uz / L2 * 0.5 * p.size, nz = ux / L2 * 0.5 * p.size, a0 = Math.atan2(nz, nx);
    for (let i = 0; i <= 12; i++) { const a = a0 + i / 12 * Math.PI; pts.push(X(-ux + 0.5 * p.size * Math.cos(a), -uz + 0.5 * p.size * Math.sin(a))); } for (let i = 0; i <= 12; i++) { const a = a0 + Math.PI + i / 12 * Math.PI; pts.push(X(ux + 0.5 * p.size * Math.cos(a), uz + 0.5 * p.size * Math.sin(a))); } pts.push(pts[0]); }
  g.fillStyle = `rgba(244,228,196,${0.9 * alpha})`; g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
  g.save(); g.clip(); const c0 = X(0, 0), rr = (p.shape === 2 ? 1.5 : 1.42) * p.size * sc; dots(c0[0], c0[1], rr, Math.round(30 + rr * 2.2), seed, 0.7 * alpha); g.restore();
  wline(pts, 1.6, 0.9 * alpha, seed, false); const m0 = X(0, 0), m1 = X(0.6 * p.size * (p.shape === 2 ? 0.5 : 1), 0); if (p.shape === 0) wline([m0, m1], 1.1, 0.5 * alpha, seed + 3, false);
}
function drawFeel() {
  const F = FG, N = FL.N, SL = FL.SL, BZ = FL.BASEZ, p = F.p; g.drawImage(BG, 0, 0);
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  if (!p) return;
  const grab = F.phase !== 'press', Pw = grab ? F.W.points() : Array.from({ length: N + 1 }, (_, k) => [0, BZ - k * SL]), P = Pw.map(q => [px(q[0]), pz(q[1])]), rad = P.map((_, i) => (0.05 - 0.032 * Math.min(i, N - 1) / (N - 1)) * SC);
  const zc = F.pr.zc, o = grab ? F.W.obj() : { x: F.pr.xAt(Math.max(0, F.i - 1)), z: BZ - zc, ax: [1, 0], az: [0, 1] }, handOn = !grab || F.W.t < Math.round(FL.TA / FL.DTT);
  // what the touch cells imagine: a faint rust patch, 36 cm square, centred where they think the touch is
  const rd = F.read;
  // the hand: a stick with a fork, from the outside; gone after it lets go
  if (handOn) { const ext = (p.shape === 2 ? 1.5 : p.shape === 1 ? 1.42 : 1) * p.size, hx0 = o.x + p.side * (ext + 0.02), hx1 = o.x + p.side * (ext + 0.42), y = pz(o.z);
    wline([[px(hx1), y], [px(hx0 + p.side * 0.05), y]], 2.4, 0.75, 311, false); wline([[px(hx0), y - 9], [px(hx0 + p.side * 0.05), y], [px(hx0), y + 9]], 2, 0.75, 312, false); }
  feelObj(p, o.x, o.z, o.ax, o.az);
  // what the touch cells imagine, laid over the object: a rust patch, 36 cm square, centred where they think the touch is
  if (rd && rd.img && F.i > 12 && !grab) { const tx = 0, tz = BZ - (rd.seg + rd.along) * SL, cw = 0.36 / 24; g.fillStyle = 'rgba(164,67,28,.3)';
    for (let i = 0; i < 24; i++) for (let j = 0; j < 24; j++) if (rd.img[i * 24 + j] > 0) { const x = tx + rd.side * ((i + 0.5) * cw - 0.18), z = tz - ((j + 0.5) * cw - 0.18); g.fillRect(px(x) - cw * SC / 2, pz(z) - cw * SC / 2, cw * SC + 0.4, cw * SC + 0.4); } }
  tube(P, rad, { act: grab ? Array.from({ length: N }, (_, k) => [F.W.d.ctrl[k], F.W.d.ctrl[N + k]]) : null, suck: new Array(N).fill(0) });
  g.fillStyle = BURN; g.beginPath(); g.arc(P[0][0], P[0][1], 6, 0, 7); g.fill();
  // the skin: one rust dot per pressure point that is squeezed
  if (!grab && F.skin) { g.fillStyle = 'rgba(164,67,28,.9)'; for (let q = 0; q < F.skin.length; q++) if (F.skin[q] > 0.02) { g.beginPath(); g.arc(px(FL.SKX[q]), pz(BZ - FL.SKZ[q]), 1.2 + 1.3 * Math.min(3, F.skin[q]), 0, 7); g.fill(); } }
  // the guess: a rust bracket beside the segment the touch cells point at, on the side they think
  if (rd && F.i > 12 && (F.sense || !grab)) { const k = rd.seg, a = Pw[k], b = Pw[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, sgn = rd.side, off = FL.radii[k] + 0.035;
    const A = [px(a[0] + sgn * nx * off), pz(a[1] + sgn * nz * off)], B2 = [px(b[0] + sgn * nx * off), pz(b[1] + sgn * nz * off)], A0 = [px(a[0] + sgn * nx * (off - 0.02)), pz(a[1] + sgn * nz * (off - 0.02))], B0 = [px(b[0] + sgn * nx * (off - 0.02)), pz(b[1] + sgn * nz * (off - 0.02))];
    g.strokeStyle = 'rgba(164,67,28,.95)'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(A0[0], A0[1]); g.lineTo(A[0], A[1]); g.lineTo(B2[0], B2[1]); g.lineTo(B0[0], B0[1]); g.stroke(); }
  // the inset: the 36 cm square centred on the arm at the height the touch cells point at, three times larger: what they imagine (rust) over what is there
  if (rd && rd.img && F.i > 12) { const S2 = 250, ix = p.side > 0 ? 70 : W - 70 - S2, iy = 96, tx = 0, tz = BZ - (rd.seg + rd.along) * SL, k2 = S2 / 0.36;
    const M = (x, z) => [ix + (rd.side * (x - tx) + 0.18) * k2 * (p.side > 0 ? 1 : -1) + (p.side > 0 ? 0 : S2), iy + (tz - z + 0.18) * k2];   // drawn the way it lies in the big picture (not mirrored)
    g.save(); g.beginPath(); g.rect(ix, iy, S2, S2); g.fillStyle = 'rgba(244,232,205,.8)'; g.fill(); g.clip();
    const pr0 = F.pr, ox = grab ? pr0.xAt(FL.NT - 1) : o.x; feelObj(p, ox, BZ - zc, [1, 0], [0, 1], 0.75, M, k2);
    { const r0 = FL.radii[rd.seg], a0 = M(-r0, 0)[0], a1 = M(r0, 0)[0]; g.fillStyle = 'rgba(232,206,170,.95)'; g.fillRect(Math.min(a0, a1), iy, Math.abs(a1 - a0), S2); wline([[a0, iy], [a0, iy + S2]], 1.6, 0.9, 77, false); wline([[a1, iy], [a1, iy + S2]], 1.6, 0.9, 78, false); }   // the arm, seen close
    const cw = 0.36 / 24; for (let i = 0; i < 24; i++) for (let j = 0; j < 24; j++) { const v = rd.img[i * 24 + j]; if (v <= -1.5) continue; const a = 0.5 / (1 + Math.exp(-v)), q = M(tx + rd.side * ((i + 0.5) * cw - 0.18), tz - ((j + 0.5) * cw - 0.18)); g.fillStyle = `rgba(164,67,28,${a.toFixed(3)})`; g.fillRect(q[0] - cw * k2 / 2, q[1] - cw * k2 / 2, cw * k2 + 0.5, cw * k2 + 0.5); }
    g.restore(); g.strokeStyle = BURN2 + '.6)'; g.lineWidth = 1.2; g.strokeRect(ix, iy, S2, S2); g.fillStyle = BURN2 + '.85)'; g.font = 'italic 14px Georgia,serif'; g.fillText('what it imagines (rust) over what is there', ix, iy - 8); g.fillText('36 cm', ix + S2 - 44, iy + S2 + 16); }
  if (F.phase === 'show') { const v = F.verdict; g.fillStyle = v.held ? BURN2 + '.9)' : 'rgba(164,67,28,.95)'; g.font = 'italic 600 30px Georgia,serif'; g.textAlign = 'center'; g.fillText(v.held ? 'held' : v.launched ? 'flung away' : 'dropped', W / 2, pz(0.55)); g.textAlign = 'left'; }
  caption(`feel, then grab · 16 segments · learned touch cells + learned bend cell${F.sense ? '' : ' · touch sense off: the bend cell is told nothing'}${feelSpeed === 8 ? ' · fast ×8' : feelSpeed < 1 ? ' · slow motion' : ''}`);
}
const SHN = ['round', 'square', 'long'];
function feelHud() {
  const F = FG, p = F.p, st = F.stat[F.sense ? 'on' : 'off']; if (!p) return;
  $('fHeld').textContent = st[0] ? `${st[1]} (${Math.round(100 * st[1] / st[0])}%)` : '0'; $('fHeldS').textContent = `of ${st[0]} object${st[0] === 1 ? '' : 's'}${F.sense ? '' : ', touch sense off'}`;
  const rd = F.read; $('fGuess').textContent = rd && F.i > 12 ? `segment ${rd.seg + 1}, ${rd.side > 0 ? 'right' : 'left'}` : '–'; $('fGuessS').textContent = rd && F.i > 12 ? `${SHN[rd.shape]}, about ${(200 * rd.size).toFixed(0)} cm across (shape and size are not used)` : "the touch cells' guess";
  $('fTruth').textContent = `segment ${p.seg + 1}, ${p.side > 0 ? 'right' : 'left'}`; $('fTruthS').textContent = `${SHN[p.shape]}, ${(200 * p.size).toFixed(0)} cm across`;
  const na = Math.round(FL.TA / FL.DTT), ph = F.phase === 'press' ? 0 : F.phase === 'show' ? 3 : F.W.t < na ? 1 : 2; $('fPhase').textContent = ['Feeling', 'Bending', 'Let go', F.verdict && F.verdict.held ? 'Held' : 'Dropped'][ph];
  $('fPhaseS').textContent = ph === 0 ? `${(F.i * 0.02).toFixed(1)} of 1.8 s` : ph === 3 ? `ended ${(100 * Math.max(0, F.verdict.drop)).toFixed(0)} cm below where it was let go` : ph === 1 ? 'the hand still holds it' : `${F.W.nseg} segment${F.W.nseg === 1 ? '' : 's'} touching`;
  for (let i = 0; i < 4; i++) $('q' + i).classList.toggle('on', i === ph);
  const on = F.stat.on, off = F.stat.off, pc = (a, b) => b ? `${Math.round(100 * a / b)}%` : '–';
  $('fNote').textContent = `This session: with touch ${on[1]} of ${on[0]} held (round ${pc(on[3][0], on[2][0])}, square ${pc(on[3][1], on[2][1])}, long ${pc(on[3][2], on[2][2])})` + (off[0] ? `; touch sense off ${off[1]} of ${off[0]}.` : '.') + ' Rust dots: pressure points being squeezed. Rust bracket: the segment and side the touch cells point at. Rust patch and the inset: what they imagine is there.';
}
function setGame(k) { const was = duo; game = k; duo = k === 'four'; $('feelUI').hidden = k !== 'feel'; $('touchUI').hidden = k !== 'touch'; $('feedUI').hidden = k === 'feel' || k === 'touch'; $('soloUI').hidden = k === 'four'; $('fourUI').hidden = k !== 'four'; $('found').textContent = k === 'touch' ? FOUND_TOUCH : k === 'feel' ? FOUND_FEEL : k === 'four' ? FOUND_FOUR : FOUND_FEED;
  if (was !== duo && mj) { newTuner(); build(); }
  cv.setAttribute('aria-label', k === 'touch' ? 'Pyrography-style drawing of a tentacle hanging in water: an object drifts into it and the tentacle pushes it, wraps round it or holds it against a pull, by touch alone' : k === 'feel' ? 'Pyrography-style drawing of a tentacle hanging from a cave roof: a hand presses an object into it, the tentacle feels it, then bends to hold it' : k === 'four' ? 'Pyrography-style drawing of four tentacles coming out of holes in the back wall, catching objects that drift past and bringing them to a mouth in the centre' : 'Pyrography-style drawing of a tentacle hanging from a cave roof, catching objects that drift past and bringing them to its mouth');
  $('status').textContent = k === 'feel' ? 'A hand presses an object into the arm. The arm feels where, then bends to hold it when the hand lets go. Both steps are learned cells; suckers are off.' : k === 'four' ? 'Four arms come out of holes in the back wall and feed the mouth in the centre. Learned cells, changed by operations, nothing retrained.' : 'A tentacle on a cave roof catches what drifts past and learns live: knocking something out of reach costs points. Settings below.'; }

// ----- touch school (owner, 2026-12-06/07): no eye, no clock, no teacher; one shared cell per segment feels its joint, the pressure on its two sides and its neighbours
// Contact school in the browser: the same world and cell as walk/tentcontact.py (lessons 5-7), on MuJoCo WASM.
//   const CT = makeContact(mj, CELLS);  const W = CT.world(16, object, {halo: 0.10, tugx: 0, aim: false});  const C = CT.cell('wrap', 16);
//   each tick (0.02 s):  const a = C.act(W); W.step(a.aR, a.aL, a.suck);
// object: {shape 0 round | 1 square | 2 long, size, rot, side +1/-1, d0, v, u, vz, tug_f, tug_a, tgt_r, tgt_a}
function makeContact(mj, CELLS) {
  const K = CELLS.const, HID = K.HID, NOUT = K.NOUT, DTT = K.DTT, SUB = K.SUB, JMAX = K.JMAX, LENGTH = K.LENGTH, BASEZ = K.BASEZ;
  const f4 = x => x.toFixed(4);
  function objGeom(p) {
    const c = 'contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"', s = p.size, rot = p.rot;
    if (p.shape === 0) return `<geom name="obj" type="cylinder" size="${f4(s)} 0.05" euler="1.5708 0 0" mass="0.1" ${c}/>`;
    if (p.shape === 1) return `<geom name="obj" type="box" size="${f4(s)} 0.05 ${f4(s)}" euler="0 ${f4(rot)} 0" mass="0.1" ${c}/>`;
    const ux = s * Math.cos(rot), uz = -s * Math.sin(rot);
    return `<geom name="obj" type="capsule" fromto="${f4(-ux)} 0 ${f4(-uz)} ${f4(ux)} 0 ${f4(uz)}" size="${f4(0.5 * s)}" mass="0.1" ${c}/>`;
  }

  function world(n, p, opts = {}) {
    const HALO = opts.halo ?? 0.10, FIELD = HALO > 0, TUGX = opts.tugx || 0, AIM = !!opts.aim, TUG_AFTER = Math.round(1.0 / DTT);
    const ox = p.side * p.d0, oz = BASEZ - p.u * LENGTH;
    const xml = CELLS.xml[n].replace('</worldbody>', `<body name="obj" pos="${f4(ox)} 0 ${f4(oz)}" gravcomp="1"><joint name="oj" type="free" damping="0.6"/>${objGeom(p)}</body></worldbody>`);
    const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);
    const bid = [], gidx = new Map();
    for (let k = 0; k < n; k++) { bid.push(mj.mj_name2id(m, 1, 's' + k)); gidx.set(mj.mj_name2id(m, 5, 'g' + k), k); }
    const ob = mj.mj_name2id(m, 1, 'obj'), og = mj.mj_name2id(m, 5, 'obj'), jn = m.body_jntadr[ob], qa = m.jnt_qposadr[jn], va = m.jnt_dofadr[jn];
    const c6 = new mj.DoubleBuffer(6), ft = new mj.DoubleBuffer(6), sl = LENGTH / n;
    const V = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => i === j ? 0 : Math.pow(0.5, Math.abs(i - j) * sl / 0.2)));
    const z2 = () => Array.from({ length: n }, () => [0, 0]);
    const W = { n, p, m, d, bid, ob, og, tick: 0, touched: false, tTouch: null, tugOn: false, pres: z2(), selfp: z2(), field: z2(), vic: z2(), aim: z2(), suck: new Array(n).fill(0), tsegs: [], nself: 0, npatch: 0,
      vel: [-p.side * p.v, 0, p.vz], tArr: Math.round((p.d0 - 0.05) / p.v / DTT), halo: HALO,
      tgt: [(p.tgt_r ?? 1) * Math.sin(p.tgt_a ?? 0), BASEZ - (p.tgt_r ?? 1) * Math.cos(p.tgt_a ?? 0)] };
    mj.mj_forward(m, d);
    const loc0 = (b, x, y, z) => { const o = 9 * b, px = d.xpos[3 * b], py = d.xpos[3 * b + 1], pz = d.xpos[3 * b + 2]; return d.xmat[o] * (x - px) + d.xmat[o + 3] * (y - py) + d.xmat[o + 6] * (z - pz); };
    W.step = function (aR, aL, suck) {
      for (let k = 0; k < n; k++) { d.ctrl[k] = aR[k]; d.ctrl[n + k] = aL[k]; d.ctrl[2 * n + k] = suck ? suck[k] : 0; W.suck[k] = suck ? suck[k] : 0; }
      W.tick++;
      if (TUGX > 0 && W.tTouch !== null && W.tick - W.tTouch >= TUG_AFTER) {      // the stream tugs the object back the way it came, give or take tug_a
        const F = TUGX * (p.tug_f || 0), a = p.tug_a || 0; d.xfrc_applied[6 * ob] = F * p.side * Math.cos(a); d.xfrc_applied[6 * ob + 1] = 0; d.xfrc_applied[6 * ob + 2] = F * Math.sin(a); W.tugOn = true;
      }
      resist(m,d); for (let s = 0; s < SUB; s++) {
        if (!W.touched) { d.qvel[va] = W.vel[0]; d.qvel[va + 1] = W.vel[1]; d.qvel[va + 2] = W.vel[2]; }      // the stream carries it until the first touch
        d.qpos[qa + 1] = 0; d.qvel[va + 1] = 0; d.qvel[va + 3] = 0; d.qvel[va + 5] = 0;                          // the object stays in the arm's plane
        mj.mj_step(m, d);
      }
      const pres = z2(), selfp = z2(), patches = new Set(), selfs = new Set();
      for (let i = 0; i < d.ncon; i++) {
        const c = d.contact.get(i), g = [c.geom[0], c.geom[1]], pos = [c.pos[0], c.pos[1], c.pos[2]]; if (c.delete) c.delete();
        for (let o = 0; o < 2; o++) {
          const me = g[o], other = g[1 - o];
          if (gidx.has(me) && (other === og || gidx.has(other))) {
            const k = gidx.get(me), s = loc0(bid[k], pos[0], pos[1], pos[2]) > 0 ? 0 : 1; mj.mj_contactForce(m, d, i, c6); const f = Math.abs(c6.GetView()[0]);
            if (other === og) { pres[k][s] += f; patches.add(k * 2 + s); } else { selfp[k][s] += f; selfs.add(k); }
          }
        }
      }
      if (patches.size) { W.touched = true; if (W.tTouch === null) W.tTouch = W.tick; }
      if (AIM) {      // target minus object, in every segment's own frame, squashed at half a metre
        const dx = W.tgt[0] - d.xpos[3 * ob], dz = W.tgt[1] - d.xpos[3 * ob + 2];
        for (let k = 0; k < n; k++) { const o = 9 * bid[k]; W.aim[k] = [Math.tanh((d.xmat[o] * dx + d.xmat[o + 6] * dz) / 0.5), Math.tanh((d.xmat[o + 2] * dx + d.xmat[o + 8] * dz) / 0.5)]; }
      }
      const field = z2();
      if (FIELD) for (const [gi, k] of gidx) {      // the touch-through layer: 0 at its edge, 1 at the surface
        const dm = mj.mj_geomDistance(m, d, gi, og, HALO, ft);
        if (dm < HALO) { const v = ft.GetView(), b = bid[k], l = dm > 0 ? loc0(b, v[3], v[4], v[5]) : loc0(b, d.xpos[3 * ob], d.xpos[3 * ob + 1], d.xpos[3 * ob + 2]); field[k][l > 0 ? 0 : 1] = Math.min(1, 1 - dm / HALO); }
      }
      const pin = pres.map((r, k) => [Math.max(Math.tanh(r[0] / 2), field[k][0]), Math.max(Math.tanh(r[1] / 2), field[k][1])]);
      W.vic = V.map(row => { let a = 0, b = 0; for (let j = 0; j < n; j++) { a += row[j] * pin[j][0]; b += row[j] * pin[j][1]; } return [Math.tanh(a), Math.tanh(b)]; });
      W.pres = pres; W.selfp = selfp; W.field = field; W.pin = pin; W.nself = selfs.size; W.npatch = patches.size; W.tsegs = [...new Set([...patches].map(x => x >> 1))].sort((a, b) => a - b);
      return patches.size;
    };
    W.pin = z2();
    W.points = function () {      // x, z of the base, every joint and the tip
      const P = bid.map(b => [d.xpos[3 * b], d.xpos[3 * b + 2]]), b = bid[n - 1], o = 9 * b; P.push([d.xpos[3 * b] - d.xmat[o + 2] * sl, d.xpos[3 * b + 2] - d.xmat[o + 8] * sl]); return P;
    };
    W.obj = function () { const o = 9 * ob; return { x: d.xpos[3 * ob], z: d.xpos[3 * ob + 2], rot: Math.atan2(-d.xmat[o + 6], d.xmat[o]) }; };
    W.free = function () { try { c6.delete(); ft.delete(); d.delete(); m.delete(); } catch (e) {} };
    return W;
  }

  function cell(name, n, opts = {}) {
    const C = CELLS.cells[name], th = C.theta, NIN = C.nin, SUCK = opts.suck ?? (name === 'grab' || name.startsWith('deliver')), MIRROR = !!opts.mirror;
    let i = 0; const W1 = [], b1 = [], W2 = [], b2 = [];
    for (let h = 0; h < HID; h++) { W1.push(th.slice(i, i + NIN)); i += NIN; } for (let h = 0; h < HID; h++) b1.push(th[i++]);
    for (let o = 0; o < NOUT; o++) { W2.push(th.slice(i, i + HID)); i += HID; } for (let o = 0; o < NOUT; o++) b2.push(th[i++]);
    let up = [], down = [], own = []; const reset = () => { up = Array.from({ length: n }, () => [0, 0]); down = Array.from({ length: n }, () => [0, 0]); own = Array.from({ length: n }, () => [0, 0]); }; reset();
    const fwd = x => { const hd = new Array(HID); for (let h = 0; h < HID; h++) { let a = b1[h]; const w = W1[h]; for (let j = 0; j < NIN; j++) a += w[j] * x[j]; hd[h] = Math.tanh(a); } const o = new Array(NOUT); for (let k = 0; k < NOUT; k++) { let a = b2[k]; const w = W2[k]; for (let h = 0; h < HID; h++) a += w[h] * hd[h]; o[k] = a; } return o; };
    const sg = u => 1 / (1 + Math.exp(-(u - 2)));
    return { name, reset, nin: NIN,
      act(W) {
        const d = W.d, aR = new Array(n), aL = new Array(n), suck = SUCK ? new Array(n) : null, nu = [], nd = [], no = [];
        for (let k = 0; k < n; k++) {
          const q = d.qpos[k] / JMAX, v = Math.tanh(d.qvel[k] / 5); let p = W.pin[k], vic = W.vic[k]; const sf = [Math.tanh(W.selfp[k][0] / 2), Math.tanh(W.selfp[k][1] / 2)];
          if (MIRROR) { p = [p[1], p[0]]; vic = [vic[1], vic[0]]; }      // operation: the touch is reported on the other side
          const ab = k > 0 ? down[k - 1] : [0, 0], be = k < n - 1 ? up[k + 1] : [0, 0], ow = own[k], am = W.aim[k];
          const xa = [-q, -v, p[0], p[1], ab[0], ab[1], be[0], be[1], ow[0], ow[1], 1, vic[0], vic[1], sf[0], sf[1], am[0], am[1]];
          const xb = [q, v, p[1], p[0], ab[1], ab[0], be[1], be[0], ow[1], ow[0], 1, vic[1], vic[0], sf[1], sf[0], -am[0], am[1]];
          const oa = fwd(xa), ob = fwd(xb);
          nu.push([Math.tanh(oa[1]), Math.tanh(ob[1])]); nd.push([Math.tanh(oa[2]), Math.tanh(ob[2])]); no.push([Math.tanh(oa[3]), Math.tanh(ob[3])]);
          aR[k] = sg(ob[0]); aL[k] = sg(oa[0]); if (suck) suck[k] = Math.max(0, Math.tanh(0.5 * (oa[4] + ob[4])));
        }
        up = nu; down = nd; own = no;
        return { aR, aL, suck };
      } };
  }
  return { world, cell, K };
}

let CT = null, touchSpeed = 1;
const TG = { W: null, C: null, p: null, t: 0, wait: 0, lesson: 'wrap', mirror: false, suckOn: false, tin: [0, 0], sess: { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }, rs: 12345 };
const TLES = { push: { halo: 0, tugx: 0, aim: false, T: 4, name: 'Push' }, wrap: { halo: 0.10, tugx: 0, aim: false, T: 4.5, name: 'Wrap' }, grab: { halo: 0.10, tugx: 8, aim: false, T: 6, name: 'Grab' }, deliver: { halo: 0.10, tugx: 0, aim: true, T: 6, name: 'Deliver' } };
function touchRnd() { TG.rs = (TG.rs * 1664525 + 1013904223) >>> 0; return TG.rs / 4294967296; }
function touchNew() {
  const G = TG, L = TLES[G.lesson], u = (a, b) => a + (b - a) * touchRnd(); if (G.W) { G.W.free(); G.W = null; }
  G.p = { shape: Math.floor(touchRnd() * 3) % 3, size: u(0.03, 0.12), rot: u(0, Math.PI), side: touchRnd() < 0.5 ? 1 : -1, d0: u(0.25, 0.4), v: u(0.3, 0.5), u: u(0.3, 0.95), vz: u(-0.1, 0.1), tug_f: u(0.3, 0.6), tug_a: u(-1, 1), tgt_r: u(0.5, 1.2), tgt_a: u(-1.2, 1.2) };
  G.W = CT.world(16, G.p, { halo: L.halo, tugx: L.tugx, aim: L.aim }); G.C = CT.cell(G.lesson, 16, { mirror: G.mirror }); G.t = 0; G.wait = 0; G.tin = [0, 0]; G.sess.obj++;
}
function touchTick() {
  const G = TG, L = TLES[G.lesson]; if (!G.W || G.wait > 40) touchNew();
  if (G.t >= Math.round(L.T / 0.02)) { G.wait++; return; }
  const a = G.C.act(G.W), k = G.W.step(a.aR, a.aL, G.suckOn ? new Array(16).fill(1) : a.suck); G.t++;
  if (G.t > G.W.tArr) { G.tin[1]++; if (k > 0) G.tin[0]++; G.sess.ticks++; if (G.W.nself > 0) G.sess.self++; G.sess.tn++; if (k > 0) G.sess.tin++; }
}
function drawTouch() {
  const G = TG, Wd = G.W, p = G.p, L = TLES[G.lesson]; g.drawImage(BG, 0, 0);
  // its own view: the arm comes out of a hole in the back wall, with open water all round (2.9 m tall, the hole 1.25 m from the top)
  const SCT = Hh / 2.9, TX = x => W / 2 + x * SCT, TZ = z => (3.45 - z) * SCT, M = (x, z) => [TX(x), TZ(z)];
  if (!Wd) return;
  const N = 16, Pw = Wd.points(), P = Pw.map(q => [TX(q[0]), TZ(q[1])]), rad = P.map((_, i) => (0.05 - 0.032 * Math.min(i, N - 1) / (N - 1)) * SCT), o = Wd.obj(), bx = [Math.cos(o.rot), -Math.sin(o.rot)], bz = [Math.sin(o.rot), Math.cos(o.rot)];
  const ext = (p.shape === 2 ? 1.5 : p.shape === 1 ? 1.42 : 1) * p.size;
  if (L.halo > 0) {      // the touch-through layer: a pale ring the skin can feel through (drawn as a circle, roughly)
    g.save(); g.beginPath(); g.arc(TX(o.x), TZ(o.z), (ext + L.halo) * SCT, 0, 7); g.fillStyle = 'rgba(164,67,28,.07)'; g.fill(); g.setLineDash([5, 6]); g.strokeStyle = 'rgba(164,67,28,.45)'; g.lineWidth = 1.2; g.stroke(); g.restore(); }
  if (L.aim) { const tx = TX(Wd.tgt[0]), ty = TZ(Wd.tgt[1]); wline([[tx - 11, ty - 11], [tx + 11, ty + 11]], 2.2, 0.9, 71, false); wline([[tx - 11, ty + 11], [tx + 11, ty - 11]], 2.2, 0.9, 72, false); g.fillStyle = BURN2 + '.8)'; g.font = 'italic 14px Georgia,serif'; g.fillText('target', tx + 15, ty + 5); }
  feelObj(p, o.x, o.z, bx, bz, 1, M, SCT);
  if (Wd.tugOn) { const a = p.tug_a, dx = p.side * Math.cos(a), dz = Math.sin(a), x0 = o.x + dx * (ext + 0.03), z0 = o.z + dz * (ext + 0.03), x1 = x0 + dx * 0.22, z1 = z0 + dz * 0.22, nx = -dz, nz = dx;      // the tug: an arrow
    wline([M(x0, z0), M(x1, z1)], 2.2, 0.8, 81, false); wline([M(x1 - dx * 0.05 + nx * 0.035, z1 - dz * 0.05 + nz * 0.035), M(x1, z1), M(x1 - dx * 0.05 - nx * 0.035, z1 - dz * 0.05 - nz * 0.035)], 2, 0.8, 82, false); }
  holeInk(P[0][0], P[0][1]);
  tube(P, rad, { act: Array.from({ length: N }, (_, k) => [Wd.d.ctrl[k], Wd.d.ctrl[N + k]]), suck: Wd.suck.map(v => v > 0.3 ? 1 : 0) });
  // what the skin feels: a rust dot beside each segment, on the side it feels, larger for more pressure (real touch or the layer)
  g.fillStyle = 'rgba(164,67,28,.9)';
  for (let k = 0; k < N; k++) for (let sd = 0; sd < 2; sd++) { const v = Wd.pin[k][sd]; if (v < 0.03) continue; const a = Pw[k], b = Pw[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, sg2 = sd === 0 ? 1 : -1, off = 0.05 - 0.032 * k / (N - 1) + 0.022;
    // side 0 is the segment's own +x; for a segment hanging straight down that is world +x
    const nx = -dz / l, nz = dx / l; g.beginPath(); g.arc(TX((a[0] + b[0]) / 2 + sg2 * nx * off), TZ((a[1] + b[1]) / 2 + sg2 * nz * off), 1 + 2.6 * v, 0, 7); g.fill(); }
  caption(`touch school · 16 segments in water · ${L.name.toLowerCase()} cell${G.mirror ? ' · touch mirrored' : ''}${G.suckOn ? ' · suckers on' : ''}${touchSpeed === 8 ? ' · fast ×8' : touchSpeed < 1 ? ' · slow motion' : ''}`);
}
function touchHud() {
  const G = TG, Wd = G.W, L = TLES[G.lesson]; if (!Wd) return; const pc = (a, b) => b ? Math.round(100 * a / b) + '%' : '–';
  $('tIn').textContent = pc(G.tin[0], G.tin[1]); $('tInS').textContent = `this object · ${pc(G.sess.tin, G.sess.tn)} over ${G.sess.obj} object${G.sess.obj === 1 ? '' : 's'}`;
  $('tSeg').textContent = String(Wd.tsegs.length); $('tSelf').textContent = pc(G.sess.self, G.sess.ticks);
  const ph = !Wd.touched ? 'Drifting in' : Wd.tugOn ? 'Tugged away' : 'Touched'; $('tNow').textContent = ph;
  $('tNowS').textContent = !Wd.touched ? 'a stream carries it to the arm' : Wd.tugOn ? `a stream pulls it with ${(8 * G.p.tug_f).toFixed(1)} N` : L.aim ? `${(100 * Math.hypot(Wd.obj().x - Wd.tgt[0], Wd.obj().z - Wd.tgt[1])).toFixed(0)} cm from the target` : 'the object is free';
  $('tNote').textContent = TNOTE[G.lesson] + ' Rust dots: what each segment feels, on the side it feels it.' + (L.halo > 0 ? ' Pale ring: the layer the skin can feel through.' : '');
}
// ----- four arms from holes in the back wall
function holeInk(x, y) {      // a dark opening with a hatched rim
  g.fillStyle = 'rgba(38,22,10,.93)'; g.beginPath(); g.ellipse(x, y, 0.1 * SC, 0.086 * SC, 0, 0, 7); g.fill();
  g.strokeStyle = BURN2 + '.55)'; g.lineWidth = 1; for (let i = 0; i < 30; i++) { const a = i / 30 * 6.283 + hn(i + x) * 0.2, r1 = 0.1 * SC, r2 = r1 + 3 + hn(i * 3 + y) * 8; g.beginPath(); g.moveTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1 * 0.86); g.lineTo(x + Math.cos(a) * r2, y + Math.sin(a) * r2 * 0.86); g.stroke(); }
  g.fillStyle = BURN2 + '.35)'; for (let j = 0; j < 40; j++) { const a = hn(j * 3.7 + x) * 6.283, r = 0.1 * SC + 6 + hn(j * 5.1 + y) * 14; g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.86, 1.2, 1.2); }
}
function drawHoles() {
  g.drawImage(BG, 0, 0);
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  const fz = pz(0.4); wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, fz + Math.sin(i * 2.3) * 1.5]), 1.8, 0.9, 9, false);
  g.fillStyle = BURN2 + '.45)'; for (let j = 0; j < 260; j++) { const x = hn(j * 3) * W, y = fz + 3 + Math.pow(hn(j * 7), 1.6) * (Hh - fz - 3); g.fillRect(x, y, 1.2, 1.2); }
  mouthInk(px(S.MOUTH[0]), pz(S.MOUTH[1]), 1, S.arms.some(A => A.held >= 0), 1.5);
  for (const A of S.arms) holeInk(px(A.piv[0]), pz(A.piv[1]));
  const N = S.n, held = new Set(S.arms.filter(A => A.held >= 0).map(A => A.held));
  const ball = b => { if (b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 4; j++) wline([[px(b.x + dd * (b.r + 0.03 + j * 0.05)), pz(b.z) + (j - 1.5) * 3], [px(b.x + dd * (b.r + 0.06 + j * 0.05)), pz(b.z) + (j - 1.5) * 3]], 1.2, 0.45 - j * 0.08, 70 + j, false); } inkObj(b, px(b.x), pz(b.z), SC, [b.ax[0], -b.ax[1]]); };
  const arm = (A, depth) => { const P = A.P.map(p => [px(p[0]), pz(p[1])]), rad = P.map((_, i) => (0.05 - 0.03 * Math.min(i, N - 1) / (N - 1)) * SC), off = 5 + 4 * depth;
    g.strokeStyle = BURN2 + '.11)'; g.lineCap = 'round'; g.lineJoin = 'round'; g.lineWidth = 2 * rad[5]; g.beginPath(); P.forEach((p, i) => { const u = Math.min(1, i / 5), x = p[0] + off * 0.7 * u, y = p[1] + off * u; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();   // its shadow on the wall: it stands off the wall, more the nearer it is to us
    if (A.held >= 0 && S.ball[A.held].on) ball(S.ball[A.held]);
    tube(P, rad, { act: A.act, suck: A.suck });
    if (A.held >= 0 && A.G) { const k = A.G.seg, a = A.P[k], b = A.P[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l * A.G.side, nz = dx / l * A.G.side, o1 = 0.075, o0 = 0.055;   // where it feels the object: the touch cells' segment and side
      g.strokeStyle = 'rgba(164,67,28,.95)'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(px(a[0] + nx * o0), pz(a[1] + nz * o0)); g.lineTo(px(a[0] + nx * o1), pz(a[1] + nz * o1)); g.lineTo(px(b[0] + nx * o1), pz(b[1] + nz * o1)); g.lineTo(px(b[0] + nx * o0), pz(b[1] + nz * o0)); g.stroke(); } };
  arm(S.arms[0], 0); arm(S.arms[1], 1);
  for (let i = 0; i < S.ball.length; i++) if (S.ball[i].on && !held.has(i)) ball(S.ball[i]);
  arm(S.arms[2], 2); arm(S.arms[3], 3);
  waterInk(); lostInk();
  caption(`water · four arms from holes in the back wall, each at its own depth · learned reach cell${opRef || opAnc ? ' with ' + [opRef ? 'reflect' : '', opAnc ? 're-anchor' : ''].filter(Boolean).join(' + ') : ', as trained'} · ${S.touchMode === 'wrap' ? 'sucker reflex + felt hook' : S.touchMode === 'hook' ? 'felt hook only' : 'sucker reflex'}${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''}`);
}
function fourHud() { const T2 = S.touchStat, ok = T2.n - T2.noskin, pc = v => ok ? Math.round(100 * v / ok) + '%' : '–';
  $('fourNote').textContent = `This session: ${S.arms.reduce((a, A) => a + A.catches, 0)} first touches, ${S.slipped || 0} slipped off again, ${S.eaten} eaten.` + (S.touchMode !== 'reflex' ? ` Touch cells at ${ok} touches: side right ${pc(T2.side)}, segment within one ${pc(T2.near)}.` : '') + ' Rust bracket: where an arm feels what it holds.'; }
function hud() {
  $('kEat').textContent = S.points !== undefined ? `${S.eaten} (${S.points} pts)` : S.eaten; $('kLost').textContent = S.lost; $('kPass').textContent = S.passed + S.faded; $('kTime').textContent = S.t.toFixed(0);
  const st = S.stage, cur = st === 'reach' ? 1 : st === 'mouth' || st === 'eat' ? 3 : 0;
  for (let i = 0; i < 4; i++) $('r' + i).classList.toggle('on', i === cur || (i === 2 && st === 'mouth'));
}
const f2 = v => v >= 10 ? v.toFixed(0) : v.toFixed(2);
function trainHud() {
  if (brain !== 'hand') { $('trTxt').textContent = 'The limp tentacle has nothing to train.'; return; }
  const left = Math.max(0, T.WIN - (S.t - T.t0)), now = (S.eaten - T.e0) - PUN * (S.lost - T.l0);
  $('trTxt').innerHTML = !train ? `Off: the tentacle uses the best settings found so far. ${T.tried} variation${T.tried === 1 ? '' : 's'} tried, ${T.kept} kept.`
    : `<b>${T.phase === 'cand' ? 'Trying a variation' : 'Running the best settings'}</b> · this window: ${now} point${now === 1 || now === -1 ? '' : 's'}, ${left.toFixed(0)} s left · ${T.tried} tried, ${T.kept} kept`
      + (T.last ? ` · last variation scored ${T.last.sc} against ${T.last.base.toFixed(1)}: ${T.last.keep ? '<b>kept</b>' : 'dropped'}` : '');
  const c = T.champ, k = T.cand;
  $('knobs').innerHTML = `<tr><th></th><th>Pull kp</th><th>Damping kd</th><th>Co-contraction</th><th>Lead</th></tr><tr><td>Best so far</td><td>${f2(c.kp)}</td><td>${f2(c.kd)}</td><td>${f2(c.cc)}</td><td>${f2(c.lead)} s</td></tr>`
    + (k && train ? `<tr><td>Trying</td><td>${f2(k.kp)}</td><td>${f2(k.kd)}</td><td>${f2(k.cc)}</td><td>${f2(k.lead)} s</td></tr>` : '');
}
let sparkN = -1;
function spark() {
  if (T.hist.length === sparkN) return; sparkN = T.hist.length;
  const c = $('spark'), q = c.getContext('2d'), w = c.width, h = c.height, Hs = T.hist.slice(-60); q.clearRect(0, 0, w, h);
  if (!Hs.length) { q.fillStyle = '#8a7a66'; q.font = '13px system-ui'; q.fillText('The first window ends after 30 s of simulated time.', 8, 38); return; }
  const lo = Math.min(0, ...Hs.map(e => e.sc)), hi = Math.max(1, ...Hs.map(e => e.sc)), y = v => h - 6 - (v - lo) / (hi - lo) * (h - 12);
  q.strokeStyle = 'rgba(128,110,90,.35)'; q.beginPath(); q.moveTo(0, y(0)); q.lineTo(w, y(0)); q.stroke();
  Hs.forEach((e, i) => { const x = 8 + i * (w - 16) / 59, won = e.phase === 'cand' && T.hist.indexOf(e) >= 0 && e.won;
    q.beginPath(); q.arc(x, y(e.sc), 5, 0, 7); if (e.phase === 'champ') { q.fillStyle = '#8a7a66'; q.fill(); } else { q.strokeStyle = '#a4431c'; q.lineWidth = 2; q.stroke(); if (won) { q.fillStyle = '#a4431c'; q.fill(); } } });
}
function loop(ts) {
  const dt = Math.min(0.1, (ts - (last || ts)) / 1000); last = ts;
  if (game === 'touch' && CT) {
    acc += dt * touchSpeed; let k = 0; const cap = touchSpeed === 8 ? 24 : 6; while (acc >= 0.02 && k < cap) { touchTick(); acc -= 0.02; k++; } if (k === cap) acc = 0;
    drawTouch(); touchHud();
  } else if (game === 'feel' && FL) {
    acc += dt * feelSpeed; let k = 0; const cap = feelSpeed === 8 ? 40 : 6; while (acc >= 0.02 && k < cap) { feelTick(); acc -= 0.02; k++; } if (k === cap) acc = 0;
    drawFeel(); feelHud();
  } else if (S) {
    acc += dt * (fast ? 8 : slow ? 0.25 : 1); let k = 0; const cap = fast ? 48 : 6;
    while (acc >= 0.02 && k < cap) {
      if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) spawn();
      S.step(); acc -= 0.02; k++;
      if (!duo && train && brain === 'hand' && T.tick(S)) { const e = T.hist[T.hist.length - 1]; if (e.phase === 'cand') e.won = T.last.keep; }
      if (S.P) { trail.push(S.P[S.n].slice()); if (trail.length > 120) trail.shift(); }
    }
    if (k === cap) acc = 0;
    if (duo) { drawHoles(); hud(); fourHud(); } else { if (dims === 3) draw3(); else draw(); hud(); trainHud(); spark(); }
  }
  requestAnimationFrame(loop);
}
const TNOTE = {
  push: 'Lesson 1. The only reward was time in touch. The arm found pushing: after the first touch it swings after the object and shoves it ahead. Try Mirror with Suckers: the same cell then pulls.',
  wrap: 'The object has a layer the skin can feel through, weak at its edge and full at the surface; every segment was rewarded for how deep it is in it, and charged for touching its own arm. The arm found wrapping, with no teacher.',
  grab: 'School 1. The cell also sets its own suckers. One second after the first touch a stream tugs the object away; the reward was still skin on the object over time.',
  deliver: 'School 2. Every segment is told where the target lies from the object. The reward was the object ending close to the target, with the arm no longer touching it.' };
const FOUND_TOUCH = 'Touch school, 16 segments in water. One shared cell per segment (209 to 281 numbers) feels its joint angle and speed, the pressure on its two sides and two message channels to each neighbour; no eye, no clock, no place on the arm, no teacher. Training: evolution; tests: 100 new objects; two training runs per lesson, the page shows one. Push (rewarded for contact time only): in touch 94% of the time after the object arrives; a limp arm 0 to 2%. Wrap (a 10 cm touch-through layer round the object, felt and rewarded per segment): 3.7 segments on the object at once, in touch 95%, touching its own arm 24% of the time (the other run: 2.2 segments, 93%, 21%). Grab (the cell sets its suckers; a tug of 2.4 to 4.8 N): in touch 97% during the tug, where the wrap alone had 81% (the other run: 92% against 90%). Deliver (every segment is told where the target lies from the object; rewarded for the object ending close to it with the arm off it): the object starts 63 cm from the target and ends 25 cm from it on average; within 15 cm and let go for 57 of 100 objects (the other run: ends at 18 cm, 37 of 100; a limp arm: 68 cm, 3 of 100). Mirror test, no training: told the touch is on the other side and with suckers on, the pushing cell pulls the object 79 to 83 cm the other way (2 cells); without suckers it just backs away. With no layer at all the wrap survived in 1 of 2 runs (not shown here). The page runs the same code as the school: positions agree to under 0.001 mm on 16 reference episodes, and the deliver lesson gives the same verdict on 100 of 100 test objects.';
const FOUND_FEED = 'Hand-written brain, streaming balls at normal speed, 20 games of 60 s, score = eaten − 2 × knocked away. Default settings: 8 segments ate 299 and knocked 61 away (score 177); 16 segments ate 173 and knocked 22 away (129). Live training for 30 simulated minutes, 3 runs per length, then the final settings on 20 fresh games: 8 segments scored 194, 170 and 202 (2 of 3 above the default); 16 segments 117, 129 and 154 (1 of 3 above). Training mostly learns to knock fewer balls away, often by eating less. Adding a small reward for contact with the held ball (0.05 per segment-second) changed the outcome in only some runs and did not help overall. Since the balls started bouncing off the roof and a floor, the default settings eat 284 / knock away 59 (8 segments) and 187 / 26 (16 segments); the training runs above were before that change. A bug fix: the arm used to be able to hold a ball it could not deliver forever; it now lets go after 6 s and cannot re-grab that ball for 3 s.';
const FOUND_FOUR = 'Four arms from holes, 16 segments each, in water; games of 60 s; 3 runs of 6 games for each line. Balls eaten per game: the reach cell as trained 5.7, 6.2, 5.0; with the reflect operation only 5.0, 5.2, 4.7; with the re-anchoring root only 6.0, 7.8, 4.3; with both 7.8, 7.3, 5.7; with both and the felt hook 8.8, 8.0, 3.5; with the felt hook and no suckers 0, 0, 0. The old two-arm mode (roof and floor, 8 segments) ate 7.3, 7.7, 5.2. So the two operations together add about one ball a game, the felt hook adds nothing on top of the suckers and cannot hold anything without them, and four arms eat no more than two did: the arms touch 65 to 80 objects a game and 55 to 66 of them slip off again at once. Reaching alone, one arm, 24 targets all round the hole, three target orders: as trained it took 1.4 to 2.2 s to get within 30 cm and never got there for 4 to 8 targets; with reflect 0.8 to 0.9 s and none missed; with both 0.7 to 0.9 s and none missed. Its final error stays near 20 cm with or without the operations. Touch in the live game (one skin reading replayed to the touch cells, on a curved moving arm, with rods, boxes and big balls they never met): side right in 95 to 97% and segment within one in 96 to 98% of about 390 touches per run. Read live without the replay the same cells know the side only after 0.4 to 0.8 s of contact. Why the hook fails here: in training a hand held the object for a second while the hook closed; in the stream the first touch knocks the object away before the hook is round it.';
const FOUND_FEEL = 'Feel, then grab, 16 segments, suckers off, on 300 test touches that were not used in training. Run with the code of this page, the arm held 81% with its own touch guess, 88% when told the true touch, and 0 of 100 with the touch sense off (the same cells in Python: 81%, 88%, 0%; same verdict on 297 of the 300). By shape with its own guess: round 84%, square 88%, long 70%. The touch cells got the side right every time and the exact segment in 80% (a miss is almost always the next 10 cm segment). Three bend cells were trained; this is the best one. The other two hold 71% and 66% with their guesses. The hand-written rule the cell copied holds 77% when it is given a touch guess, so this cell is a little above its teacher and the other two are below it. Feeding game: ' + FOUND_FEED;
try {
  const [{ default: loadMujoco }, data, fdata, cdata] = await Promise.all([import('../tentacle/mujoco.js'), fetch('../tentacle/tent.json').then(r => r.json()), fetch('../tentacle/feel.json').then(r => r.json()).catch(() => null), fetch('../tentacle/contact.json').then(r => r.json()).catch(() => null)]);
  R = data; FLD = fdata; mj = await loadMujoco(); if (FLD) FL = makeFeel(mj, FLD); if (cdata) CT = makeContact(mj, cdata);
  const games = FL ? [['feel', 'Feel, then grab (learned cells)'], ['four', 'Four arms from holes (learned cells)'], ['feed', 'Feeding (hand-written brain)']] : [['four', 'Four arms from holes (learned cells)'], ['feed', 'Feeding (hand-written brain)']];
  group($('grips'), FL ? [['wrap', 'Sucker reflex + felt hook'], ['reflex', 'Sucker reflex only'], ['hook', 'Felt hook only']] : [['reflex', 'Sucker reflex only']], () => FL ? grip : 'reflex', k => { grip = k; build(); });
  const opsUI = () => { const el = $('opsel'); el.innerHTML = ''; for (const [k, label, get, set] of [['r', 'Reflect', () => opRef, v => { opRef = v; }], ['a', 'Re-anchoring root (full turn)', () => opAnc, v => { opAnc = v; }]]) { const b = document.createElement('button'); b.textContent = label; b.setAttribute('aria-pressed', String(get())); b.onclick = () => { set(!get()); build(); opsUI(); }; el.appendChild(b); } }; opsUI();
  group($('gspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => fast ? 8 : slow ? 0.25 : 1, k => { fast = k === 8; slow = k === 0.25; $('fast').setAttribute('aria-pressed', String(fast)); $('slow').setAttribute('aria-pressed', String(slow)); });
  if (CT) games.unshift(['touch', 'Touch school (learned cells)']);
  group($('games'), games, () => game, k => { setGame(k); acc = 0; });
  group($('fsense'), [[true, 'Touch sense on'], [false, 'Off (the bend cell is told nothing)']], () => FG.sense, k => { FG.sense = k; });
  group($('fspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => feelSpeed, k => { feelSpeed = k; });
  if (CT) { const les = Object.keys(TLES).filter(k => cdata.cells[k]).map(k => [k, TLES[k].name]); if (!cdata.cells[TG.lesson]) TG.lesson = les[0][0];
    group($('tless'), les, () => TG.lesson, k => { TG.lesson = k; TG.sess = { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }; touchNew(); });
    const topsUI = () => { const el = $('tops'); el.innerHTML = ''; for (const [label, get, set] of [['Mirror the touch', () => TG.mirror, v => { TG.mirror = v; }], ['Suckers on', () => TG.suckOn, v => { TG.suckOn = v; }]]) { const b = document.createElement('button'); b.textContent = label; b.setAttribute('aria-pressed', String(get())); b.onclick = () => { set(!get()); TG.sess = { obj: 0, self: 0, ticks: 0, tin: 0, tn: 0 }; touchNew(); topsUI(); }; el.appendChild(b); } }; topsUI();
    group($('tspeed'), [[1, 'Normal'], [0.25, 'Slow motion'], [8, 'Fast ×8']], () => touchSpeed, k => { touchSpeed = k; }); }
  build(); setGame(CT ? 'touch' : FL ? 'feel' : 'feed'); group($('games'), games, () => game, k => { setGame(k); acc = 0; }); requestAnimationFrame(loop);
} catch (e) { $('status').textContent = 'Could not start the physics engine: ' + e.message; }
</script>
</body>
<script src="../style/pin.js" data-pin="#cave"></script></html>
