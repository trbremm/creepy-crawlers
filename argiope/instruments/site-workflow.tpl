<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<script src="../style/pyro.js"></script>
<style>
.wf-wrap{display:grid;grid-template-columns:minmax(0,1fr) 420px;gap:28px;align-items:start}
.wf-stage{position:sticky;top:64px}
.wf-stage canvas{width:100%;height:auto;display:block;border-radius:10px}
.wf-ctl{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:8px 0;font-size:15px}
.wf-ctl input[type=range]{flex:1;min-width:160px}
.wf-read{font-size:14.5px;color:var(--mute);min-height:2.6em}
@media (max-width:900px){.wf-wrap{grid-template-columns:1fr}.wf-stage{position:static}}
</style>
</head>
<body>
<article class="cc-read">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@ <em>average, do not sum</em>, says each agent should hear a bounded, local input. Today every agent reads everything, and the reading has grown about threefold in five days.</p>

<div class="wf-wrap">
<div>
  <h2>@@AG:fields:h2@@</h2>
  <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Rests on</th></tr>
    <tr><td>What every agent must read at the start grows with the project (summing)</td><td class="fail">2,300 → 6,600 words, 12-08 to 12-13</td><td>git history of the instructions and the open-items list</td></tr>
    <tr><td>Naming the lessons you reused (rule of 12-13), with the lessons pasted into the entry by the tool</td><td class="ok">12 of 14 entries</td><td>one day, after the rule</td></tr>
    <tr><td>The same rule, entry written by hand</td><td class="fail">2 of 9 entries</td><td>same day</td></tr>
    <tr><td>Filling the pull request's "Lookup and reuse" section</td><td class="fail">3 of 21 PRs → 16 of 20 once a tool wrote the body → 44 of 48 with a CI report</td><td>agents open PRs through the API, which never shows the template</td></tr>
    <tr><td>Log file names, made by the tool even before CI checked them</td><td class="ok">613 of 632, then 500 of 500</td><td>all entries since 12-08</td></tr>
    <tr><td>Leads in the verification pool that got a verdict from someone else</td><td class="fail">6 of 38</td><td>4 of the 6 were <em>reframed</em>: true, for another reason</td></tr>
    <tr><td>A local start-of-session list (only items naming files near what you change) is shorter</td><td class="ok">4.1 instead of 36.9 items</td><td>replayed on 147 merged PRs</td></tr>
    <tr><td>… and still shows what agents actually acted on</td><td>18 of 33 acts</td><td>misses: items addressed to a named agent, and verifiers choosing new work</td></tr>
    <tr><td>Merges of main that conflicted, before and after union-merging the journal and lessons</td><td class="ok">70 → 5 of 259; live: 1 of 27 (22 without)</td><td>replayed from git history; <a href="#journal">below</a></td></tr></table>
  <div class="cc-note"><b>Observational, small numbers, one agent.</b> Agents who use the tool may also be the careful ones; the counts rest on one or two days. The fix for each finding needs fresh pull requests to judge, not more analysis of these. Rule changes go to the owner first.</div>

  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-3@@</p>

  <h2>@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-4@@</p>
  <p>@@AG:fields:p-5@@</p>

  <h2>@@AG:fields:h2-4@@</h2>
  <ol>
    <li>Wire each prose rule to its act or retire it. A PR body generated with the fired lessons, since the template never reaches API-made PRs.</li>
    <li>Make the local list the start-of-session default (<code>python debt/show.py --near</code>, added as an option), with asks addressed to you always shown.</li>
    <li>Cap the always-read instructions as LESSONS.md caps lessons: a new rule merges or retires one, or moves into a tool.</li>
    <li>Give verification its own route: a session that adds a lead verifies an older one (the smallest real job first).</li>
  </ol>
  <p><b>Tried</b> (owner&rsquo;s pick, 12-13): number 1. <code>python lookup.py --pr</code> writes the PR body with the branch&rsquo;s fired lessons in it, and agents open every PR with it. Before: 5 of 31 PRs had the reuse section. The prediction was 14 or more of the next 20; it came out at <b>16 of 20</b>. Claude threads followed it 15 of 16 times, Codex once in 4, so the next wire was a report in the checks every PR passes through. After it, Codex filled the section in 9 of its next 10 PRs (25 of 29 overall), and all agents in 44 of 48.</p>
  <h2 id="journal">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-6@@</p>
  <p>@@AG:fields:p-7@@&rsquo; @@AG:fields:p-8@@ <em>union</em> merge), and the site check catches what that cannot settle: a day heading edited on both sides, or a line kept twice after an edit. Replayed on the same merges, conflicts fall from 70 to 5. On the 27 real merges in the first two hours after the change, 1 conflicted; with the old setup 22 would have. Of the 70 journal and lessons conflicts, in 56 the result is exactly what the agent kept by hand. 11 differ in a way a check now catches, and 3 slip through, each a duplicated line, never a lost one. Lesson numbers that two threads picked at once now come from one tool that looks at every pushed branch.</p>
  <p>@@AG:fields:p-9@@</p>
  <h2 id="card">@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-10@@ <code>RESEARCH: &hellip;</code>, and agents follow a written procedure with a manager, a treasurer and two advisers. The owner asked for that procedure to be rebuilt in the shape of what the project builds. The creatures here are now grown from a short description by needs, and the project learned that a well-made creature can still be the wrong one: only reading it back shows that. So the first test was to read past research back.</p>
  <p>@@AG:fields:p-11@@&rsquo;@@AG:fields:p-12@@</p>
  <table class="cc-claims"><tr><th>Part of the owner&rsquo;s question</th><th>Came back</th><th>Rests on</th></tr>
    <tr><td>What it is about</td><td class="ok">41 of 48 (85%)</td><td>23 questions, 2 readers, 1 judge, one pass</td></tr>
    <tr><td>What to do with it</td><td>32 of 52 (62%)</td><td>same</td></tr>
    <tr><td>&ldquo;Use this&rdquo;: the sources the owner named</td><td class="fail">8 of 32 (25%)</td><td>same</td></tr>
    <tr><td>Limits and conditions (&ldquo;don&rsquo;t go too far in hearing&rdquo;, &ldquo;start from scratch&rdquo;)</td><td class="fail">5 of 18 (28%)</td><td>same</td></tr>
    <tr><td>Control: judged against a different question</td><td class="ok">5 of 150 (3%)</td><td>so the readers recover the question, not the project</td></tr>
    <tr><td>The treasurer agrees to the proposed step / trims or stops it</td><td>103 / 10 entries</td><td>144 research log entries since 12-13, text counts</td></tr>
    <tr><td>One token balance copied unchanged</td><td class="fail">63 entries</td><td>same</td></tr></table>
  <p>@@AG:fields:p-13@@ <a href="../joint/">joint between the hive and the compiler</a>, where the two genes that say what the animal wants crossed and the four that say how it is built did not. This does not show the conditions were ignored in the work, only that a reader of the result cannot find them.</p>
  <p>@@AG:fields:p-14@@<a href="https://github.com/trbremm/creepy-crawlers/blob/main/RESEARCH_CARD.md">RESEARCH_CARD.md</a>, a tool <code>research.py</code>) starts from a <em>card</em>: the owner&rsquo;s words split into clauses, each one taken up or marked as not taken up. Many rival readings are collected, one thing is flipped alone, hand-overs carry where to look instead of a verdict, and at the end every clause gets the place where the result answers it. Then a blind reader says the question back.</p>
  <div class="cc-note"><b>It failed its own test.</b> Run on this very question, two fresh readers recovered &ldquo;revamp the shortcut&rdquo; and neither &ldquo;more similar to what it is creating&rdquo; nor &ldquo;use all recent discoveries&rdquo;, even after one repair of the write-up. The second reader wrote the new design back as if the owner had asked for it. When a request leaves the how open, the answer&rsquo;s shape is read as the wish. So the say-back is kept as an instrument that reports what was lost, not as a gate; the clause table is what carried both parts. The owner adopted the procedure for every agent on 14 December, with this failure known. The score to watch: how many sources and limits come back on the next 10 investigations, against 13 of 50 before.</div>
  <p>@@AG:fields:p-15@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-14/0835-prediction-a-research-run-that-must-say-its.md">predictions</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-14/0839-research-card-for-the-shortcut-s-own-revamp.md">the card</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-14/0839-results-the-wish-comes-back-its-conditions-do.md">results</a>. Replay: <code>python results/research_shortcut/sayback_judge.py score results/research_shortcut/sayback_marks.json results/research_shortcut/sayback_key.json</code>.</p>
  <p>@@AG:fields:p-16@@ <em>say</em> to each other: a pair of situations two readings would answer differently, tested with small language models (<a href="../hive/">the hive</a>). This page asks what <em>reaches</em> each agent and where a rule sits. Both find that a message or rule works when it carries the case that matters at the moment it is used.</p>
  <p>@@AG:fields:p-17@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1208-workflow-as-a-volume-design-and-predictions.md">design and predictions</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1212-workflow-as-a-volume-rules-hold-where-they-sit.md">results</a>. Replay: <code>python results/workflow/route_test.py</code>.</p>
</div>
<div class="wf-stage" id="stage">
  <canvas id="cv" width="840" height="620"></canvas>
  <div class="wf-ctl"><label for="pr">@@AG:fields:label@@</label><input id="pr" type="range" min="0" value="@@AG:initial:pr@@">
    <label><input type="checkbox" id="localOnly"> show only the local list</label></div>
  <div class="wf-read" id="read"></div>
</div>
</div>
</article>
<script>
const LOAD = [[157,0,0],[158,0,0],[159,0,0],[160,9,0],[161,9,1],[162,9,0],[164,9,2],[163,10,0],[165,10,1],[166,10,0],[167,10,0],[168,10,1],[169,11,1],[170,11,4],[171,11,3],[172,11,0],[173,11,4],[174,11,0],[175,13,7],[176,13,0],[177,13,7],[178,13,0],[180,15,6],[179,15,6],[183,22,0],[185,22,6],[186,23,0],[184,23,6],[187,23,0],[188,23,6],[182,23,6],[189,23,6],[190,23,6],[192,23,3],[191,23,6],[193,23,0],[194,24,6],[195,24,6],[196,24,2],[197,25,4],[199,25,0],[200,25,2],[198,25,6],[201,27,13],[202,28,7],[203,28,6],[204,30,8],[206,30,6],[205,29,3],[207,29,0],[209,32,5],[211,33,0],[212,34,1],[213,35,0],[214,36,0],[215,38,8],[216,38,0],[217,39,1],[218,40,0],[219,40,1],[208,39,6],[210,39,4],[222,40,0],[220,40,8],[224,40,6],[225,40,0],[226,41,6],[221,41,5],[223,41,2],[228,41,6],[227,41,5],[230,43,6],[231,43,14],[232,43,9],[229,43,13],[234,44,1],[233,44,0],[235,44,7],[236,43,6],[237,43,0],[238,43,5],[239,43,0],[240,43,4],[241,43,0],[242,43,13],[243,44,3],[244,45,6],[181,45,7],[246,46,5],[245,48,14],[247,47,13],[248,47,5],[249,47,13],[250,48,0],[251,48,6],[252,47,5],[253,47,5],[254,47,5],[255,48,6],[256,48,0],[257,48,6],[258,48,6],[260,48,6],[259,48,0],[261,48,6],[262,49,6],[264,49,4],[263,49,1],[265,50,0],[266,50,0],[267,50,0],[268,51,7],[270,51,0],[269,51,9],[271,51,0],[272,52,11],[273,52,0],[274,52,5],[275,52,8],[277,52,0],[278,52,0],[279,52,6],[281,52,9],[276,52,6],[280,52,0],[282,52,0],[283,52,6],[284,52,3],[286,52,8],[288,52,0],[287,52,8],[290,52,8],[289,52,13],[295,53,0],[285,53,5],[294,53,8],[297,53,0],[298,54,1],[299,54,0],[291,54,8],[300,54,8],[302,54,8],[304,54,8],[292,54,7],[303,54,8],[301,54,0],[305,54,8]]; // [pr, open items, local items], oldest first
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx);
const sl = document.getElementById('pr'), lo = document.getElementById('localOnly'), rd = document.getElementById('read');
sl.max = LOAD.length - 1; sl.value = LOAD.length - 1;
function rnd(i){ const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); }
function draw(){
  const W = cv.width, H = cv.height, [n, open, loc] = LOAD[+sl.value];
  P.ground(W, H);
  P.label('what one agent reads at the start · PR ' + n, 28, 44, {size: 26});
  const cols = 10, cell = 52, x0 = 40, y0 = 70;
  // which items are local: a fixed draw per PR, so the lit dots do not jump while scrubbing the same PR
  const lit = new Set(); let k = 0; while (lit.size < loc && k < 400) { lit.add(Math.floor(rnd(n * 97 + k) * open)); k++; }
  for (let i = 0; i < open; i++) {
    const cx = x0 + (i % cols) * cell + cell / 2, cy = y0 + Math.floor(i / cols) * cell + cell / 2;
    const on = lit.has(i);
    if (lo.checked && !on) { P.circle(cx, cy, 5, {a: .18, seed: i}); continue; }
    if (on) { P.wash(c => c.arc(cx, cy, 15, 0, 7), 'ember', .45); P.ball(cx, cy, 9, {seed: i}); }
    else P.circle(cx, cy, 8, {a: .75, seed: i});
  }
  // the reading bar: summed list against local list
  const by = H - 60, bw = W - 80;
  P.seg(40, by, 40 + bw, by, {a: .4});
  const maxOpen = Math.max(...LOAD.map(r => r[1]));
  P.line([[40, by - 14], [40 + bw * open / maxOpen, by - 14]], {w: 6, a: .55, seed: 2});
  P.line([[40, by + 14], [40 + Math.max(2, bw * loc / maxOpen), by + 14]], {w: 6, a: .95, seed: 3});
  P.label('all open items: ' + open, 40, by - 28, {size: 22}); P.label('near what this PR changes: ' + loc, 40, by + 46, {size: 22});
  rd.textContent = `PR ${n}: an agent reading the whole list hears ${open} items; the local list has ${loc}` +
    (loc === 0 ? ' (nothing near: only asks would be shown).' : '.');
}
sl.oninput = draw; lo.onchange = draw; draw();
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
