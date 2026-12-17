<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="What this project believes, told from a burnt dot on wood to a small animal that wants things: six distances, one drawing that changes as you read.">
<style>
.idea{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:clamp(18px,4vw,56px);max-width:1180px;margin:0 auto;padding:clamp(18px,4vw,40px) clamp(14px,3vw,28px) 40px}
.idea .stagecol{position:relative}
.idea .stage{position:sticky;top:14px}
.idea canvas{display:block;width:100%;aspect-ratio:1.1;border-radius:16px;box-shadow:0 1px 0 var(--line),0 18px 44px -26px rgba(58,34,21,.7)}
.idea .cap{font:italic 500 16px/1.4 var(--serif);color:var(--mute);margin:10px 4px 0;min-height:2.8em}
.dist{min-height:78vh;display:flex;flex-direction:column;justify-content:center;padding:6vh 0}
.dist:first-of-type{min-height:60vh;justify-content:flex-start;padding-top:0}
.dist .n{font:700 13px var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--lv,var(--acc))}
.dist h2{font:700 clamp(28px,3.6vw,40px)/1.1 var(--serif);margin:6px 0 12px}
.dist p{font-size:19px;line-height:1.6;max-width:34em;margin:0 0 12px}
.dist p.line{font:italic 500 clamp(21px,2.4vw,25px)/1.45 var(--serif);color:var(--ink)}
.dist a.go{font-weight:600}
@media (max-width:820px){.idea{grid-template-columns:1fr}.idea .stagecol{order:-1;position:sticky;top:0;z-index:5;background:var(--bg);padding-bottom:6px}.idea .stage{position:relative;top:0}.idea canvas{aspect-ratio:1.6}.dist{min-height:70vh}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="idea">
  <div class="texts">
    <section class="dist lv-idea" data-scene="burn">
      <p class="cc-kicker">@@AG:fields:p@@</p>
      <h1 class="cc-title">@@AG:fields:h1@@</h1>
      <p class="line">@@AG:fields:p-2@@</p>
      <p>@@AG:fields:p-3@@</p>
      <div style="height:5vh"></div>
      <span class="n">1 · the burner</span>
      <h2>@@AG:fields:h2@@</h2>
      <p>@@AG:fields:p-4@@</p>
      <p>@@AG:fields:p-5@@</p>
    </section>

    <section class="dist lv-volume" data-scene="moire">
      <span class="n">2 · two combs</span>
      <h2>@@AG:fields:h2-2@@</h2>
      <p>@@AG:fields:p-6@@</p>
      <p>@@AG:fields:p-7@@ <a class="go" href="../volume/moire.html">The listening tree</a> still uses two rhythms that way.</p>
    </section>

    <section class="dist lv-volume" data-scene="ring">
      <span class="n">3 · one rule</span>
      <h2>@@AG:fields:h2-3@@</h2>
      <p>@@AG:fields:p-8@@</p>
      <p>@@AG:fields:p-9@@ <a class="go" href="../volume/seams.html">How seams work</a>.</p>
    </section>

    <section class="dist lv-creatures" data-scene="bug">
      <span class="n">4 · the doodle bug</span>
      <h2>@@AG:fields:h2-4@@</h2>
      <p>@@AG:fields:p-10@@</p>
      <p>@@AG:fields:p-11@@ <a class="go" href="../#creatures">Meet them</a>.</p>
    </section>

    <section class="dist lv-parts" data-scene="shelf">
      <span class="n">5 · the shelf</span>
      <h2>@@AG:fields:h2-5@@</h2>
      <p>@@AG:fields:p-12@@</p>
      <p>@@AG:fields:p-13@@ <a class="go" href="../catalog/">The shelves</a>.</p>
    </section>

    <section class="dist lv-method" data-scene="lean">
      <span class="n">6 · leaner, not bigger</span>
      <h2>@@AG:fields:h2-6@@</h2>
      <p>@@AG:fields:p-14@@</p>
      <p class="line">@@AG:fields:p-15@@</p>
      <p><a class="go" href="../method/">The method</a> · <a class="go" href="../journal/">the journal</a> · <a class="go" href="../">back to the animals</a></p>
    </section>
  </div>
  <div class="stagecol"><div class="stage">
    <canvas id="idea" role="img" aria-label="A drawing that changes with the text: a burnt line, two ring patterns making a moire, a ring with a seam, a doodled bug, parts on a shelf, a small ring beside a tangle."></canvas>
    <p class="cap" id="cap"></p>
  </div></div>
</main>
<script src="../style/pyro.js"></script>
<script src="idea.js"></script>
</body>
</html>
